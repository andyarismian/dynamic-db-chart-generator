from typing import List, Dict, Any, Optional
import pandas as pd
import re


class ChartGenerator:
    """
    Format query results for charts and tables
    """
    
    def format_for_chart(
        self,
        data: List[Dict[str, Any]],
        intent: str = "chart",
        preferred_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Format query results for Chart.js
        """
        # Handle both list of dicts and DataFrame
        if isinstance(data, pd.DataFrame):
            df = data
        else:
            if not data:
                return {}
            df = pd.DataFrame(data)
        
        # Check if DataFrame is empty
        if df.empty:
            return {}
        
        # Use preferred type or detect automatically
        chart_type = preferred_type if preferred_type else self._detect_chart_type(df, intent)
        
        # Get labels and values
        if len(df.columns) == 2:
            # Simple 2-column data: determine which column is label vs value
            # Strategy: categorical/text column = label, numeric column = value
            
            col1_numeric = pd.api.types.is_numeric_dtype(df.iloc[:, 0])
            col2_numeric = pd.api.types.is_numeric_dtype(df.iloc[:, 1])
            
            # Default: first column = label, second = value
            label_col_idx = 0
            value_col_idx = 1
            
            # If first is numeric but second is not, swap them
            if col1_numeric and not col2_numeric:
                label_col_idx = 1
                value_col_idx = 0
            
            label_col_name = df.columns[label_col_idx]
            value_col_name = df.columns[value_col_idx]
            
            labels = df[label_col_name].tolist()
            values = df[value_col_name].tolist()
            
            return {
                "type": chart_type,
                "labels": [str(label) for label in labels],
                "datasets": [{
                    "label": value_col_name,
                    "data": values,
                    "backgroundColor": self._generate_colors(len(values)),
                    "borderColor": self._generate_colors(len(values), alpha=1),
                    "borderWidth": 1
                }]
            }
        else:
            # Multiple columns - use first as labels, rest as datasets
            labels = df.iloc[:, 0].tolist()
            datasets = []
            
            # Generate colors for all datasets at once
            all_colors = self._generate_colors(len(df.columns) - 1)
            
            for idx, col in enumerate(df.columns[1:]):
                datasets.append({
                    "label": col,
                    "data": df[col].tolist(),
                    "backgroundColor": all_colors[idx],
                    "borderColor": self._generate_colors(len(df.columns) - 1, alpha=1)[idx],
                    "borderWidth": 1
                })
            
            return {
                "type": chart_type,
                "labels": [str(label) for label in labels],
                "datasets": datasets
            }
    
    def format_for_table(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Format query results for table display
        """
        if not data:
            return {"headers": [], "rows": []}
        
        # Get headers from first row
        headers = list(data[0].keys())
        
        # Get rows
        rows = []
        for row in data:
            rows.append([row[header] for header in headers])
        
        return {
            "headers": headers,
            "rows": rows
        }
    
    def _detect_chart_type(self, df: pd.DataFrame, intent: str = "chart") -> str:
        """
        Auto-detect best chart type based on data
        Supported types: bar, line, pie, doughnut, radar, polarArea
        """
        num_rows = len(df)
        num_cols = len(df.columns)
        
        # If only 2 columns
        if num_cols == 2:
            # Check if categorical data (good for pie/doughnut chart)
            if num_rows <= 6:
                return "doughnut"  # Better for small categories
            elif num_rows <= 12:
                return "pie"
            # Many rows, use bar chart
            elif num_rows <= 30:
                return "bar"
            # Too many rows, use line chart
            else:
                return "line"
        
        # Multiple columns - check if time series
        if self._is_time_series(df):
            return "line"
        
        # Multiple columns, use bar chart for comparison
        return "bar"
    
    def _is_time_series(self, df: pd.DataFrame) -> bool:
        """Check if first column contains time/date data"""
        first_col = df.iloc[:, 0]
        # Check if column name suggests date/time
        col_name = df.columns[0].lower()
        if any(word in col_name for word in ['date', 'time', 'year', 'month', 'day', 'tanggal', 'tahun', 'bulan']):
            return True
        # Check if values look like dates
        if first_col.dtype == 'object':
            sample = str(first_col.iloc[0]) if len(first_col) > 0 else ""
            if re.match(r'\d{4}[-/]\d{2}', sample) or re.match(r'\d{2}[-/]\d{2}[-/]\d{4}', sample):
                return True
        return False
    
    def _generate_colors(self, count: int, alpha: float = 0.6) -> List[str]:
        """
        Generate color palette for charts
        """
        colors = [
            f'rgba(54, 162, 235, {alpha})',   # Blue
            f'rgba(255, 99, 132, {alpha})',   # Red
            f'rgba(75, 192, 192, {alpha})',   # Green
            f'rgba(255, 206, 86, {alpha})',   # Yellow
            f'rgba(153, 102, 255, {alpha})',  # Purple
            f'rgba(255, 159, 64, {alpha})',   # Orange
            f'rgba(199, 199, 199, {alpha})',  # Grey
            f'rgba(83, 102, 255, {alpha})',   # Indigo
            f'rgba(255, 99, 255, {alpha})',   # Pink
            f'rgba(99, 255, 132, {alpha})',   # Lime
        ]
        
        # Repeat colors if needed
        while len(colors) < count:
            colors.extend(colors)
        
        return colors[:count]
