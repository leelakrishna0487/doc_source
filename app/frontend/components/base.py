"""Base components for the Streamlit frontend"""

import streamlit as st
from typing import Dict, Any, List, Optional, Callable, Union
from datetime import datetime, time
import json

class BaseComponent:
    """Base class for all frontend components"""
    
    def __init__(self, key: str = None):
        self.key = key or self.__class__.__name__.lower()
    
    def render(self) -> Any:
        """Render the component - to be implemented by subclasses"""
        raise NotImplementedError

class Card(BaseComponent):
    """Reusable card component"""
    
    def __init__(self, title: str = None, subtitle: str = None, key: str = None):
        super().__init__(key)
        self.title = title
        self.subtitle = subtitle
    
    def render(self, content_func: Callable = None):
        """Render a card with optional content function"""
        with st.container():
            # Card styling
            st.markdown("""
            <style>
            .card {
                background: white;
                padding: 1.5rem;
                border-radius: 0.5rem;
                box-shadow: 0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.24);
                margin-bottom: 1rem;
                border: 1px solid #e1e5e9;
            }
            .card-title {
                font-size: 1.25rem;
                font-weight: 600;
                margin-bottom: 0.5rem;
                color: #1f2937;
            }
            .card-subtitle {
                font-size: 0.875rem;
                color: #6b7280;
                margin-bottom: 1rem;
            }
            </style>
            """, unsafe_allow_html=True)
            
            st.markdown('<div class="card">', unsafe_allow_html=True)
            
            if self.title:
                st.markdown(f'<div class="card-title">{self.title}</div>', unsafe_allow_html=True)
            
            if self.subtitle:
                st.markdown(f'<div class="card-subtitle">{self.subtitle}</div>', unsafe_allow_html=True)
            
            # Render content if provided
            if content_func:
                content_func()
            
            st.markdown('</div>', unsafe_allow_html=True)

class StatusBadge(BaseComponent):
    """Status badge component"""
    
    STATUS_COLORS = {
        'pending': '#fbbf24',
        'running': '#3b82f6',
        'completed': '#10b981',
        'failed': '#ef4444',
        'cancelled': '#6b7280',
        'scheduled': '#8b5cf6'
    }
    
    def __init__(self, status: str, key: str = None):
        super().__init__(key)
        self.status = status.lower()
    
    def render(self):
        """Render status badge"""
        color = self.STATUS_COLORS.get(self.status, '#6b7280')
        
        st.markdown(f"""
        <span style="
            background-color: {color};
            color: white;
            padding: 0.25rem 0.75rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 500;
            text-transform: uppercase;
        ">{self.status}</span>
        """, unsafe_allow_html=True)

class PriorityBadge(BaseComponent):
    """Priority badge component"""
    
    PRIORITY_COLORS = {
        'low': '#10b981',
        'normal': '#3b82f6',
        'high': '#f59e0b',
        'urgent': '#ef4444'
    }
    
    def __init__(self, priority: str, key: str = None):
        super().__init__(key)
        self.priority = priority.lower()
    
    def render(self):
        """Render priority badge"""
        color = self.PRIORITY_COLORS.get(self.priority, '#6b7280')
        
        st.markdown(f"""
        <span style="
            background-color: {color};
            color: white;
            padding: 0.25rem 0.75rem;
            border-radius: 0.375rem;
            font-size: 0.75rem;
            font-weight: 500;
            text-transform: uppercase;
        ">{self.priority}</span>
        """, unsafe_allow_html=True)

class MetricCard(BaseComponent):
    """Metric display card"""
    
    def __init__(self, title: str, value: str, delta: str = None, 
                 delta_color: str = "normal", key: str = None):
        super().__init__(key)
        self.title = title
        self.value = value
        self.delta = delta
        self.delta_color = delta_color
    
    def render(self):
        """Render metric card"""
        st.metric(
            label=self.title,
            value=self.value,
            delta=self.delta,
            delta_color=self.delta_color
        )

class DataTable(BaseComponent):
    """Enhanced data table component"""
    
    def __init__(self, data: List[Dict], columns: List[str] = None, 
                 actions: List[Dict] = None, key: str = None):
        super().__init__(key)
        self.data = data
        self.columns = columns
        self.actions = actions or []
    
    def render(self):
        """Render data table with actions"""
        if not self.data:
            st.info("No data to display")
            return
        
        # Create columns for data + actions
        if self.actions:
            cols = st.columns(len(self.columns or self.data[0].keys()) + 1)
        else:
            cols = st.columns(len(self.columns or self.data[0].keys()))
        
        # Header row
        headers = self.columns or list(self.data[0].keys())
        for i, header in enumerate(headers):
            cols[i].write(f"**{header.replace('_', ' ').title()}**")
        
        if self.actions:
            cols[-1].write("**Actions**")
        
        # Data rows
        for row_idx, row in enumerate(self.data):
            for i, header in enumerate(headers):
                value = row.get(header, "")
                
                # Special formatting for certain fields
                if header == 'status':
                    with cols[i]:
                        StatusBadge(str(value)).render()
                elif header == 'priority':
                    with cols[i]:
                        PriorityBadge(str(value)).render()
                elif isinstance(value, datetime):
                    cols[i].write(value.strftime("%Y-%m-%d %H:%M"))
                elif isinstance(value, list):
                    cols[i].write(", ".join(map(str, value[:3])) + ("..." if len(value) > 3 else ""))
                else:
                    cols[i].write(str(value))
            
            # Action buttons
            if self.actions:
                with cols[-1]:
                    action_cols = st.columns(len(self.actions))
                    for j, action in enumerate(self.actions):
                        if action_cols[j].button(
                            action['label'], 
                            key=f"{self.key}_action_{action['key']}_{row_idx}",
                            help=action.get('help', '')
                        ):
                            if 'callback' in action:
                                action['callback'](row)

class FormField(BaseComponent):
    """Base form field component"""
    
    def __init__(self, label: str, key: str, help_text: str = None, 
                 required: bool = False):
        super().__init__(key)
        self.label = label
        self.help_text = help_text
        self.required = required
    
    def get_label(self):
        """Get formatted label with required indicator"""
        label = self.label
        if self.required:
            label += " *"
        return label

class TextInput(FormField):
    """Text input field"""
    
    def __init__(self, label: str, key: str, placeholder: str = None, 
                 max_chars: int = None, **kwargs):
        super().__init__(label, key, **kwargs)
        self.placeholder = placeholder
        self.max_chars = max_chars
    
    def render(self, value: str = ""):
        """Render text input"""
        return st.text_input(
            label=self.get_label(),
            value=value,
            placeholder=self.placeholder,
            max_chars=self.max_chars,
            help=self.help_text,
            key=self.key
        )

class TextArea(FormField):
    """Text area field"""
    
    def __init__(self, label: str, key: str, placeholder: str = None, 
                 height: int = None, **kwargs):
        super().__init__(label, key, **kwargs)
        self.placeholder = placeholder
        self.height = height
    
    def render(self, value: str = ""):
        """Render text area"""
        return st.text_area(
            label=self.get_label(),
            value=value,
            placeholder=self.placeholder,
            height=self.height,
            help=self.help_text,
            key=self.key
        )

class SelectBox(FormField):
    """Select box field"""
    
    def __init__(self, label: str, key: str, options: List[Any], 
                 format_func: Callable = None, **kwargs):
        super().__init__(label, key, **kwargs)
        self.options = options
        self.format_func = format_func or str
    
    def render(self, value: Any = None):
        """Render select box"""
        index = 0
        if value and value in self.options:
            index = self.options.index(value)
        
        return st.selectbox(
            label=self.get_label(),
            options=self.options,
            index=index,
            format_func=self.format_func,
            help=self.help_text,
            key=self.key
        )

class MultiSelect(FormField):
    """Multi-select field"""
    
    def __init__(self, label: str, key: str, options: List[Any], 
                 format_func: Callable = None, **kwargs):
        super().__init__(label, key, **kwargs)
        self.options = options
        self.format_func = format_func or str
    
    def render(self, value: List[Any] = None):
        """Render multi-select"""
        return st.multiselect(
            label=self.get_label(),
            options=self.options,
            default=value or [],
            format_func=self.format_func,
            help=self.help_text,
            key=self.key
        )

class NumberInput(FormField):
    """Number input field"""
    
    def __init__(self, label: str, key: str, min_value: float = None, 
                 max_value: float = None, step: float = 1.0, **kwargs):
        super().__init__(label, key, **kwargs)
        self.min_value = min_value
        self.max_value = max_value
        self.step = step
    
    def render(self, value=None):
        """Render number input"""
        # Determine if we're working with floats or integers based on step
        use_float = isinstance(self.step, float) or (self.min_value is not None and isinstance(self.min_value, float)) or (self.max_value is not None and isinstance(self.max_value, float))
        
        # Convert all values to the same type
        if use_float:
            # Use float for all values
            min_val = float(self.min_value) if self.min_value is not None else None
            max_val = float(self.max_value) if self.max_value is not None else None
            step_val = float(self.step)
            default_val = float(value) if value is not None else None
        else:
            # Use int for all values
            min_val = int(self.min_value) if self.min_value is not None else None
            max_val = int(self.max_value) if self.max_value is not None else None
            step_val = int(self.step)
            default_val = int(value) if value is not None else None
        
        return st.number_input(
            label=self.get_label(),
            min_value=min_val,
            max_value=max_val,
            value=default_val,
            step=step_val,
            help=self.help_text,
            key=self.key
        )

class CheckBox(FormField):
    """Checkbox field"""
    
    def render(self, value: bool = False):
        """Render checkbox"""
        return st.checkbox(
            label=self.get_label(),
            value=value,
            help=self.help_text,
            key=self.key
        )

class TimeInput(FormField):
    """Time input field"""
    
    def render(self, value: time = None):
        """Render time input"""
        return st.time_input(
            label=self.get_label(),
            value=value or time(9, 0),
            help=self.help_text,
            key=self.key
        )

class DateInput(FormField):
    """Date input field"""
    
    def render(self, value: datetime = None):
        """Render date input"""
        return st.date_input(
            label=self.get_label(),
            value=value,
            help=self.help_text,
            key=self.key
        )

class JsonViewer(BaseComponent):
    """JSON viewer component"""
    
    def __init__(self, data: Dict[str, Any], expanded: bool = False, key: str = None):
        super().__init__(key)
        self.data = data
        self.expanded = expanded
    
    def render(self):
        """Render JSON viewer"""
        with st.expander("View Configuration", expanded=self.expanded):
            st.json(self.data)

class ConfirmDialog(BaseComponent):
    """Confirmation dialog component"""
    
    def __init__(self, title: str, message: str, key: str = None):
        super().__init__(key)
        self.title = title
        self.message = message
    
    def render(self) -> bool:
        """Render confirmation dialog and return user choice"""
        with st.container():
            st.warning(f"**{self.title}**")
            st.write(self.message)
            
            col1, col2, col3 = st.columns([1, 1, 2])
            
            confirm = col1.button("Confirm", type="primary", key=f"{self.key}_confirm")
            cancel = col2.button("Cancel", key=f"{self.key}_cancel")
            
            return confirm

class LoadingSpinner(BaseComponent):
    """Loading spinner component"""
    
    def __init__(self, message: str = "Loading...", key: str = None):
        super().__init__(key)
        self.message = message
    
    def render(self):
        """Render loading spinner"""
        with st.spinner(self.message):
            return True

class AlertMessage(BaseComponent):
    """Alert message component"""
    
    def __init__(self, message: str, alert_type: str = "info", key: str = None):
        super().__init__(key)
        self.message = message
        self.alert_type = alert_type
    
    def render(self):
        """Render alert message"""
        if self.alert_type == "success":
            st.success(self.message)
        elif self.alert_type == "error":
            st.error(self.message)
        elif self.alert_type == "warning":
            st.warning(self.message)
        else:
            st.info(self.message)