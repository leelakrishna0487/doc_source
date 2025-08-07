# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **File Storage Enhancements**
  - Added automatic file extension detection based on URL and MIME type in `FileStorage`
  - Added metadata storage functionality to persist file metadata as JSON
  - Added metadata retrieval method `get_file_metadata()` for accessing stored file information
  - Enhanced `store_raw_file()` to use proper file extensions instead of defaulting to `.bin`
  - Improved documentation with detailed parameter descriptions for file storage methods

### Changed

### Fixed

### Removed

---

## How to Update This Changelog

When making changes to the project:

1. Add new entries under the `[Unreleased]` section
2. Use the appropriate category: `Added`, `Changed`, `Fixed`, or `Removed`
3. Provide clear, concise descriptions of changes
4. Include the affected component/module when relevant
5. When releasing a version, move unreleased changes to a new version section

### Categories

- **Added** for new features
- **Changed** for changes in existing functionality
- **Fixed** for any bug fixes
- **Removed** for now removed features
