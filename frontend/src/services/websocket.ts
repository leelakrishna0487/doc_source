import { WS_BASE_URL } from '@/utils/constants';
import type { ExecutionProgress } from '@/types/job';

export interface WebSocketMessage {
  type: string;
  data: unknown;
  timestamp?: number;
}

interface WebSocketConfig {
  url?: string;
  maxReconnectAttempts?: number;
  reconnectDelay?: number;
  maxReconnectDelay?: number;
  heartbeatInterval?: number;
}

export class WebSocketService {
  private ws: WebSocket | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts: number;
  private reconnectDelay: number;
  private maxReconnectDelay: number;
  private heartbeatInterval: number;
  private heartbeatTimer: NodeJS.Timeout | null = null;
  private subscribers = new Map<string, Set<(data: any) => void>>();
  private isConnecting = false;
  private url: string;
  private connectionStatusCallbacks = new Set<(status: 'connected' | 'disconnected' | 'connecting') => void>();

  constructor(config: WebSocketConfig = {}) {
    this.url = config.url || this.getWebSocketUrl();
    this.maxReconnectAttempts = config.maxReconnectAttempts || 5;
    this.reconnectDelay = config.reconnectDelay || 1000;
    this.maxReconnectDelay = config.maxReconnectDelay || 30000;
    this.heartbeatInterval = config.heartbeatInterval || 30000; // 30 seconds
  }

  private getWebSocketUrl(): string {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const baseUrl = WS_BASE_URL || `${protocol}//${window.location.host}`;
    return `${baseUrl}/ws`;
  }

  connect(): void {
    if (this.ws?.readyState === WebSocket.OPEN || this.isConnecting) {
      return;
    }

    this.isConnecting = true;
    this.notifyConnectionStatus('connecting');
    
    try {
      this.ws = new WebSocket(this.url);
      
      this.ws.onopen = this.handleOpen.bind(this);
      this.ws.onmessage = this.handleMessage.bind(this);
      this.ws.onclose = this.handleClose.bind(this);
      this.ws.onerror = this.handleError.bind(this);
    } catch (error) {
      console.error('WebSocket connection error:', error);
      this.isConnecting = false;
      this.notifyConnectionStatus('disconnected');
      this.scheduleReconnect();
    }
  }

  private handleOpen(): void {
    console.log('WebSocket connected');
    this.isConnecting = false;
    this.reconnectAttempts = 0;
    this.reconnectDelay = 1000;
    this.notifyConnectionStatus('connected');
    this.startHeartbeat();
  }

  private handleMessage(event: MessageEvent): void {
    try {
      const message: WebSocketMessage = JSON.parse(event.data);
      
      // Handle heartbeat pong
      if (message.type === 'pong') {
        return;
      }
      
      this.notifySubscribers(message.type, message.data);
    } catch (error) {
      console.error('Error parsing WebSocket message:', error);
    }
  }

  private handleClose(event: CloseEvent): void {
    console.log('WebSocket disconnected:', event.code, event.reason);
    this.isConnecting = false;
    this.ws = null;
    this.stopHeartbeat();
    this.notifyConnectionStatus('disconnected');
    
    // Don't reconnect if it was a normal closure
    if (event.code !== 1000 && event.code !== 1001) {
      this.scheduleReconnect();
    }
  }

  private handleError(error: Event): void {
    console.error('WebSocket error:', error);
    this.isConnecting = false;
    this.notifyConnectionStatus('disconnected');
  }

  private scheduleReconnect(): void {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.error('Max reconnection attempts reached');
      return;
    }

    this.reconnectAttempts++;
    const delay = Math.min(
      this.reconnectDelay * Math.pow(2, this.reconnectAttempts - 1), 
      this.maxReconnectDelay
    );
    
    console.log(`Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts})`);
    
    setTimeout(() => {
      this.connect();
    }, delay);
  }

  private startHeartbeat(): void {
    this.stopHeartbeat();
    this.heartbeatTimer = setInterval(() => {
      if (this.ws?.readyState === WebSocket.OPEN) {
        this.send('ping', { timestamp: Date.now() });
      }
    }, this.heartbeatInterval);
  }

  private stopHeartbeat(): void {
    if (this.heartbeatTimer) {
      clearInterval(this.heartbeatTimer);
      this.heartbeatTimer = null;
    }
  }

  private notifySubscribers(type: string, data: any): void {
    const subscribers = this.subscribers.get(type);
    if (subscribers) {
      subscribers.forEach(callback => {
        try {
          callback(data);
        } catch (error) {
          console.error('Error in WebSocket subscriber callback:', error);
        }
      });
    }
  }

  private notifyConnectionStatus(status: 'connected' | 'disconnected' | 'connecting'): void {
    this.connectionStatusCallbacks.forEach(callback => {
      try {
        callback(status);
      } catch (error) {
        console.error('Error in connection status callback:', error);
      }
    });
  }

  subscribe(channel: string, callback: (data: any) => void): () => void {
    if (!this.subscribers.has(channel)) {
      this.subscribers.set(channel, new Set());
    }
    
    this.subscribers.get(channel)!.add(callback);
    
    // Auto-connect when first subscriber is added
    if (this.getTotalSubscribers() === 1) {
      this.connect();
    }
    
    // Return unsubscribe function
    return () => {
      this.unsubscribe(channel, callback);
    };
  }

  unsubscribe(channel: string, callback: (data: any) => void): void {
    const subscribers = this.subscribers.get(channel);
    if (subscribers) {
      subscribers.delete(callback);
      
      if (subscribers.size === 0) {
        this.subscribers.delete(channel);
      }
    }
    
    // Disconnect if no subscribers
    if (this.getTotalSubscribers() === 0) {
      this.disconnect();
    }
  }

  onConnectionStatusChange(callback: (status: 'connected' | 'disconnected' | 'connecting') => void): () => void {
    this.connectionStatusCallbacks.add(callback);
    
    // Immediately call with current status
    callback(this.connectionState as any);
    
    return () => {
      this.connectionStatusCallbacks.delete(callback);
    };
  }

  private getTotalSubscribers(): number {
    let total = 0;
    this.subscribers.forEach(subscribers => {
      total += subscribers.size;
    });
    return total;
  }

  disconnect(): void {
    if (this.ws) {
      this.ws.close(1000, 'Client disconnect');
      this.ws = null;
    }
    this.isConnecting = false;
    this.reconnectAttempts = 0;
    this.stopHeartbeat();
    this.notifyConnectionStatus('disconnected');
  }

  // Job-specific subscription methods
  subscribeToJob(jobId: string, callback: (update: any) => void): () => void {
    return this.subscribe(`job:${jobId}`, callback);
  }

  subscribeToExecution(executionId: string, callback: (progress: ExecutionProgress) => void): () => void {
    return this.subscribe(`execution:${executionId}`, callback);
  }

  subscribeToSystemEvents(callback: (event: any) => void): () => void {
    return this.subscribe('system', callback);
  }

  subscribeToJobStatus(callback: (status: any) => void): () => void {
    return this.subscribe('job_status', callback);
  }

  subscribeToNotifications(callback: (notification: any) => void): () => void {
    return this.subscribe('notification', callback);
  }

  // Send message to server
  send(type: string, data: any): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      const message: WebSocketMessage = { 
        type, 
        data, 
        timestamp: Date.now() 
      };
      this.ws.send(JSON.stringify(message));
    } else {
      console.warn('WebSocket is not connected. Message not sent:', { type, data });
    }
  }

  // Request specific data
  requestJobUpdates(jobId: string): void {
    this.send('subscribe_job', { job_id: jobId });
  }

  requestExecutionUpdates(executionId: string): void {
    this.send('subscribe_execution', { execution_id: executionId });
  }

  // Get connection status
  get isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }

  get connectionState(): string {
    if (!this.ws) return 'disconnected';
    
    switch (this.ws.readyState) {
      case WebSocket.CONNECTING:
        return 'connecting';
      case WebSocket.OPEN:
        return 'connected';
      case WebSocket.CLOSING:
        return 'closing';
      case WebSocket.CLOSED:
        return 'disconnected';
      default:
        return 'unknown';
    }
  }

  // Get connection statistics
  getStats() {
    return {
      isConnected: this.isConnected,
      connectionState: this.connectionState,
      reconnectAttempts: this.reconnectAttempts,
      subscriberCount: this.getTotalSubscribers(),
      channels: Array.from(this.subscribers.keys()),
    };
  }
}

// Export singleton instance
export const wsService = new WebSocketService();
