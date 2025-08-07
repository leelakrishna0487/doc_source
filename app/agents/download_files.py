import os
import asyncio
from typing import List, Optional, Dict, Any
from urllib.parse import urlparse, urljoin
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
from bs4 import BeautifulSoup
import mimetypes
from app.agents.base import BaseAgent, AgentStatus

# To test direct download, try:
# url = "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"
# result = await DownloadFileAgent().download_from_url(url)
# print(result)

class DownloadFileAgent(BaseAgent):
    def __init__(self, downloads_path: Optional[str] = None):
        super().__init__("DownloadFileAgent")
        # All crawl4ai config is handled here for agentic encapsulation
        from crawl4ai import BrowserConfig
        if downloads_path is None:
            # Always resolve to the project root 'downloads' directory
            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
            downloads_path = os.path.join(project_root, "downloads")
        os.makedirs(downloads_path, exist_ok=True)
        self.downloads_path = downloads_path
        self.browser_config = BrowserConfig(accept_downloads=True, downloads_path=self.downloads_path)

    @staticmethod
    def is_direct_download(url: str) -> bool:
        # Heuristic: if URL ends with a common downloadable file extension
        file_exts = [
            ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".csv", ".zip", ".rar", ".tar", ".gz", ".ppt", ".pptx", ".txt", ".json"
        ]
        path = urlparse(url).path.lower()
        return any(path.endswith(ext) for ext in file_exts)

    async def execute(self, url: str, *args, **kwargs) -> Dict[str, Any]:
        """
        Execute the download agent with BaseAgent interface.
        """
        await self.start()
        try:
            self.set_status(AgentStatus.RUNNING)
            self.log_info(f"Downloading from: {url}")
            result = await self.download_from_url(url)
            self.set_status(AgentStatus.COMPLETED)
            self._emit_event("download_completed", {
                "url": url,
                "files_downloaded": len(result.get("downloaded_files", []))
            })
            return {
                "status": "success",
                "result": result
            }
        except Exception as e:
            self.log_error("Download failed", e)
            self.set_status(AgentStatus.FAILED)
            return {
                "status": "error",
                "error": str(e),
                "result": None
            }
        finally:
            await self.stop()

    async def download_from_url(self, url: str) -> Dict[str, Any]:
        # All crawl4ai imports are here for full agent encapsulation
        from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
        result = {
            "url": url,
            "downloaded_files": [],
            "status": "",
            "message": ""
        }
        async with AsyncWebCrawler(config=self.browser_config) as crawler:
            crawl_result = await crawler.arun(url=url)
            # print("[DEBUG] Crawl result:", crawl_result)  # Uncomment for verbose/debug mode
            files = getattr(crawl_result, 'downloaded_files', []) or []
            # print("[DEBUG] downloaded_files:", files)  # Uncomment for verbose/debug mode
            # --- DEBUG: Print crawl_result headers and status ---
            response_headers = getattr(crawl_result, 'response_headers', {}) or {}
            status_code = getattr(crawl_result, 'status_code', None)
            # print(f"[DEBUG] crawl_result.response_headers: {response_headers}")  # Uncomment for verbose/debug mode
            # print(f"[DEBUG] crawl_result.status_code: {status_code}")  # Uncomment for verbose/debug mode
            content_type = response_headers.get('content-type', '').lower()
            print(f"[DEBUG] crawl_result.content_type: {content_type}")  # Uncomment for verbose/debug mode
            content_disp = response_headers.get('content-disposition', '')
            # print(f"[DEBUG] crawl_result.content_disposition: {content_disp}")  # Uncomment for verbose/debug mode
            downloadable_types = [
                'application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument',
                'application/zip', 'application/vnd.ms-excel', 'application/vnd.ms-powerpoint',
                'application/octet-stream', 'text/csv', 'application/x-rar-compressed', 'application/gzip'
            ]
            is_downloadable = (
                any(ct in content_type for ct in downloadable_types) or
                ('filename=' in content_disp)
            )
            # If it's a downloadable response but no files were saved, trigger fallback
            if (status_code == 200 and is_downloadable and not files):
                print(f"[DEBUG] Detected downloadable response via headers, triggering fallback HTTP GET for {url}")
                try:
                    import aiohttp
                    import traceback
                    async with aiohttp.ClientSession() as session:
                        async with session.get(url) as resp:
                            print(f"[DEBUG] HTTP fallback: Response status: {resp.status}")
                            print(f"[DEBUG] HTTP fallback: Response headers: {dict(resp.headers)}")
                            ct = resp.headers.get('content-type', '').lower()
                            cd = resp.headers.get('content-disposition', '')
                            if resp.status == 200 and (any(ct2 in ct for ct2 in downloadable_types) or ('filename=' in cd)):
                                from urllib.parse import urlparse
                                import hashlib
                                parsed = urlparse(url)
                                base = os.path.basename(parsed.path)
                                # Prefer filename from content-disposition
                                if cd and 'filename=' in cd:
                                    import re
                                    fname = re.findall('filename="?([^";]+)', cd)
                                    if fname:
                                        base = fname[0]
                                if not base:
                                    base = 'downloaded_file'
                                hash_part = hashlib.md5(url.encode()).hexdigest()[:8]
                                filename = f"{hash_part}_{base}"
                                file_path = os.path.join(self.downloads_path, filename)
                                print(f"[DEBUG] HTTP fallback saving file to {file_path}")
                                with open(file_path, 'wb') as f:
                                    f.write(await resp.read())
                                files = [file_path]
                                print(f"[DEBUG] HTTP fallback: File saved to {file_path}")
                            else:
                                print(f"[DEBUG] HTTP fallback: Not a downloadable content-type or bad status: {resp.status} {ct}")
                except Exception as e:
                    print(f"[DEBUG] HTTP fallback failed: {e}")
                    traceback.print_exc()
                print(f"[DEBUG] HTTP fallback: Ended direct download for {url}")
            # Fallback: check for result.pdf and save it manually if present
            if not files:
                pdf_bytes = getattr(crawl_result, 'pdf', None)
                if pdf_bytes:
                    from urllib.parse import urlparse
                    import hashlib
                    parsed = urlparse(url)
                    base = os.path.basename(parsed.path)
                    if not base.endswith('.pdf'):
                        base = base + '.pdf'
                    hash_part = hashlib.md5(url.encode()).hexdigest()[:8]
                    filename = f"{hash_part}_{base}"
                    file_path = os.path.join(self.downloads_path, filename)
                    print(f"[DEBUG] Saving PDF fallback to {file_path}")
                    with open(file_path, 'wb') as f:
                        f.write(pdf_bytes)
                    files = [file_path]
            # Hybrid fallback: direct HTTP GET if still no files
            if not files:
                print(f"[DEBUG] HTTP fallback: Starting direct download for {url}")
                try:
                    import aiohttp
                    import traceback
                    async with aiohttp.ClientSession() as session:
                        async with session.get(url) as resp:
                            print(f"[DEBUG] HTTP fallback: Response status: {resp.status}")
                            print(f"[DEBUG] HTTP fallback: Response headers: {dict(resp.headers)}")
                            content_type = resp.headers.get('content-type', '').lower()
                            print(f"[DEBUG] HTTP fallback: Content type: {content_type}")
                            if resp.status == 200 and any(
                                ct in content_type for ct in [
                                    'application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument',
                                    'application/zip', 'application/vnd.ms-excel', 'application/vnd.ms-powerpoint',
                                    'application/octet-stream', 'text/csv', 'application/x-rar-compressed', 'application/gzip'
                                ]):
                                # Compose a filename
                                from urllib.parse import urlparse
                                import hashlib
                                parsed = urlparse(url)
                                base = os.path.basename(parsed.path)
                                # Try to get filename from content-disposition
                                cd = resp.headers.get('content-disposition')
                                if cd and 'filename=' in cd:
                                    import re
                                    fname = re.findall('filename="?([^";]+)', cd)
                                    if fname:
                                        base = fname[0]
                                if not base:
                                    base = 'downloaded_file'
                                # Use hash to avoid collisions
                                hash_part = hashlib.md5(url.encode()).hexdigest()[:8]
                                filename = f"{hash_part}_{base}"
                                file_path = os.path.join(self.downloads_path, filename)
                                print(f"[DEBUG] HTTP fallback saving file to {file_path}")
                                with open(file_path, 'wb') as f:
                                    f.write(await resp.read())
                                files = [file_path]
                                print(f"[DEBUG] HTTP fallback: File saved to {file_path}")
                            else:
                                print(f"[DEBUG] HTTP fallback: Not a downloadable content-type or bad status: {resp.status} {content_type}")
                except Exception as e:
                    print(f"[DEBUG] HTTP fallback failed: {e}")
                    traceback.print_exc()
                print(f"[DEBUG] HTTP fallback: Ended direct download for {url}")

            result["downloaded_files"] = files
            result["status"] = "success" if files else "no_files"
            result["message"] = "File(s) downloaded." if files else "No files downloaded."
            result["content_type"] = content_type
            return result

class DownloadFileAPI:
    def __init__(self, agent: Optional[DownloadFileAgent] = None):
        self.agent = agent or DownloadFileAgent()

    async def download(self, url: str) -> Dict[str, Any]:
        return await self.agent.download_from_url(url)

# Optional: CLI/standalone usage for agentic testability

def _agent_cli():
    import asyncio
    import sys
    if len(sys.argv) < 2:
        print("Usage: python download_files.py <url>")
        return
    url = sys.argv[1]
    agent = DownloadFileAgent()
    result = asyncio.run(agent.download_from_url(url))
    print(result)


class DownloadFileAPI:
    def __init__(self, agent: Optional[DownloadFileAgent] = None):
        self.agent = agent or DownloadFileAgent()

    async def download(self, url: str) -> Dict[str, Any]:
        return await self.agent.download_from_url(url)
