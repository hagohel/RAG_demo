from dataclasses import dataclass, field, asdict
from typing import List, Dict
from datetime import datetime
import time
import pandas as pd
import plotly.express as px
import streamlit as st
import json
from pathlib import Path

@dataclass
class QueryMetrics:
    retrieval_time: float = 0.0
    synthesis_time: float = 0.0
    verification_time: float = 0.0
    refinement_time: float = 0.0
    total_time: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    success: bool = True
    query: str = ""
    final_response: str = ""
    initial_response: str = ""
    verification_result: str = ""
    context: str = ""
    retrieval_accuracy: float = 0.0
    synthesis_accuracy: float = 0.0
    verification_accuracy: float = 0.0
    overall_accuracy: float = 0.0

    def to_dict(self):
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data

    @classmethod
    def from_dict(cls, data):
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)

class PerformanceTracker:
    def __init__(self):
        self.metrics_file = Path("metrics_history.json")
        self.query_history: List[QueryMetrics] = []
        self.total_queries = 0
        self.successful_queries = 0
        self.load_metrics()

    def load_metrics(self):
        """Load metrics from file if it exists"""
        if self.metrics_file.exists():
            try:
                with open(self.metrics_file, 'r') as f:
                    data = json.load(f)
                    self.total_queries = data['total_queries']
                    self.successful_queries = data['successful_queries']
                    self.query_history = [
                        QueryMetrics.from_dict(m) for m in data['query_history']
                    ]
            except Exception as e:
                print(f"Error loading metrics: {e}")

    def save_metrics(self):
        """Save metrics to file"""
        data = {
            'total_queries': self.total_queries,
            'successful_queries': self.successful_queries,
            'query_history': [m.to_dict() for m in self.query_history]
        }
        with open(self.metrics_file, 'w') as f:
            json.dump(data, f, indent=2)

    def add_query_metrics(self, metrics: QueryMetrics):
        """Add new query metrics and save to file"""
        self.query_history.append(metrics)
        self.total_queries += 1
        if metrics.success:
            self.successful_queries += 1
        self.save_metrics()

    def get_average_times(self) -> Dict[str, float]:
        """Calculate average processing times"""
        if not self.query_history:
            return {
                "avg_retrieval": 0.0,
                "avg_synthesis": 0.0,
                "avg_verification": 0.0,
                "avg_refinement": 0.0,
                "avg_total": 0.0
            }
        
        n = len(self.query_history)
        return {
            "avg_retrieval": sum(q.retrieval_time for q in self.query_history) / n,
            "avg_synthesis": sum(q.synthesis_time for q in self.query_history) / n,
            "avg_verification": sum(q.verification_time for q in self.query_history) / n,
            "avg_refinement": sum(q.refinement_time for q in self.query_history) / n,
            "avg_total": sum(q.total_time for q in self.query_history) / n
        }
    
    def get_success_rate(self) -> float:
        """Calculate query success rate"""
        if self.total_queries == 0:
            return 0.0
        return (self.successful_queries / self.total_queries) * 100

    def to_dict(self):
        """Convert tracker data to dictionary format"""
        return {
            'total_queries': self.total_queries,
            'success_rate': self.get_success_rate(),
            'average_times': self.get_average_times(),
            'query_history': [m.to_dict() for m in self.query_history]
        }

    def display_metrics_dashboard(self, container):
        """Display simplified metrics dashboard"""
        with container:
            # Add custom CSS for consistent styling
            st.markdown("""
                <style>
                /* Make all text white in Performance Metrics */
                [data-testid="stMetricValue"], 
                [data-testid="stMetricLabel"],
                [data-testid="stMetricDelta"] {
                    color: white !important;
                }
                
                /* Make buttons consistent size */
                .stButton > button,
                .stDownloadButton > button {
                    width: 100% !important;
                    background: linear-gradient(45deg, #2A4365, #4299E1) !important;
                    color: white !important;
                }
                </style>
            """, unsafe_allow_html=True)

            # Statistics in two rows
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Queries", self.total_queries)
            with col2:
                st.metric("Success Rate", f"{self.get_success_rate():.1f}%")
            with col3:
                avg_acc = self.get_average_accuracy()
                st.metric("Overall Accuracy", f"{avg_acc['avg_overall_acc']:.1f}%")
            with col4:
                st.metric("Avg Response Time", f"{self.get_average_times()['avg_total']:.2f}s")
            
            # Control buttons in equal columns
            col1, col2 = st.columns(2)  # Equal width columns
            with col1:
                if st.button("Reset", key="reset_metrics", use_container_width=True):
                    self.query_history = []
                    self.total_queries = 0
                    self.successful_queries = 0
                    if self.metrics_file.exists():
                        self.metrics_file.unlink()
                    st.experimental_rerun()
            
            with col2:
                if self.query_history:
                    metrics_json = json.dumps(self.to_dict(), indent=2)
                    st.download_button(
                        "Export",
                        metrics_json,
                        "metrics.json",
                        "application/json",
                        use_container_width=True
                    )

            # Chart with fixed size
            if self.query_history:
                avg_times = self.get_average_times()
                times_df = pd.DataFrame({
                    'Stage': ['Retrieval', 'Synthesis', 'Verification', 'Refinement'],
                    'Time (s)': [
                        avg_times['avg_retrieval'],
                        avg_times['avg_synthesis'],
                        avg_times['avg_verification'],
                        avg_times['avg_refinement']
                    ]
                })
                
                fig = px.bar(times_df, 
                            x='Stage', 
                            y='Time (s)',
                            title='Avg. Processing Time',
                            height=300)
                
                fig.update_layout(
                    margin=dict(l=20, r=20, t=30, b=20),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    title_font_color='white',
                    xaxis_title_font_color='white',
                    yaxis_title_font_color='white'
                )
                
                st.plotly_chart(fig, use_container_width=True)

            # Add accuracy chart after the time chart
            if self.query_history:
                acc_metrics = self.get_average_accuracy()
                acc_df = pd.DataFrame({
                    'Stage': ['Retrieval', 'Synthesis', 'Verification', 'Overall'],
                    'Accuracy (%)': [
                        acc_metrics['avg_retrieval_acc'],
                        acc_metrics['avg_synthesis_acc'],
                        acc_metrics['avg_verification_acc'],
                        acc_metrics['avg_overall_acc']
                    ]
                })
                
                fig2 = px.bar(acc_df,
                             x='Stage',
                             y='Accuracy (%)',
                             title='Avg. Accuracy by Stage',
                             height=300)
                
                fig2.update_layout(
                    margin=dict(l=20, r=20, t=30, b=20),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    title_font_color='white',
                    xaxis_title_font_color='white',
                    yaxis_title_font_color='white'
                )
                
                st.plotly_chart(fig2, use_container_width=True)

            # Add accuracy metrics display
            self.display_accuracy_metrics()

    def display_query_history(self):
        """Display query history with text items and dropdown arrows"""
        if not self.query_history:
            st.info("No queries yet")
            return
        
        # Add custom CSS for styling
        st.markdown("""
            <style>
            /* Style for expander headers */
            .streamlit-expanderHeader {
                background-color: transparent !important;
                color: white !important;
                font-size: 1em !important;
                padding: 8px 12px !important;
                border: none !important;
            }
            .streamlit-expanderHeader:hover {
                background-color: rgba(66, 153, 225, 0.1) !important;
            }
            /* Remove default Streamlit expander styling */
            .streamlit-expanderContent {
                border: none !important;
                background-color: transparent !important;
            }
            /* Style for details sections */
            .detail-section {
                margin: 10px 0;
                padding: 10px;
                border-radius: 4px;
            }
            </style>
        """, unsafe_allow_html=True)
        
        for i, query_metric in enumerate(reversed(self.query_history)):
            query_text = query_metric.query[:100] + "..." if len(query_metric.query) > 100 else query_metric.query
            
            # Create columns for the query details
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f"**Q{i+1}:** {query_text}")
            
            with col2:
                show_details = st.button("▼ Show Details", key=f"btn_{i}", use_container_width=True)
                
            if show_details:
                st.write("**Query:**", query_metric.query)
                st.write("**Response:**", query_metric.final_response)
                
                metric_cols = st.columns(4)
                metric_cols[0].metric("Retrieval", f"{query_metric.retrieval_time:.2f}s")
                metric_cols[1].metric("Synthesis", f"{query_metric.synthesis_time:.2f}s")
                metric_cols[2].metric("Verification", f"{query_metric.verification_time:.2f}s")
                metric_cols[3].metric("Refinement", f"{query_metric.refinement_time:.2f}s")
                
                st.write("**Initial Response:**")
                st.write(query_metric.initial_response)
                
                st.write("**Verification:**")
                st.write(query_metric.verification_result)
                
                st.write("**Context:**")
                st.write(query_metric.context)
                
                st.markdown("---")

    def get_average_accuracy(self) -> Dict[str, float]:
        """Calculate average accuracy metrics"""
        if not self.query_history:
            return {
                "avg_retrieval_acc": 0.0,
                "avg_synthesis_acc": 0.0,
                "avg_verification_acc": 0.0,
                "avg_overall_acc": 0.0
            }
        
        n = len(self.query_history)
        return {
            "avg_retrieval_acc": sum(q.retrieval_accuracy for q in self.query_history) / n,
            "avg_synthesis_acc": sum(q.synthesis_accuracy for q in self.query_history) / n,
            "avg_verification_acc": sum(q.verification_accuracy for q in self.query_history) / n,
            "avg_overall_acc": sum(q.overall_accuracy for q in self.query_history) / n
        }

    def calculate_retrieval_accuracy(self, context: str, query: str) -> float:
        """Calculate semantic similarity between query and context"""
        try:
            # Check if sentence_transformers is installed
            try:
                from sentence_transformers import SentenceTransformer, util
            except ImportError:
                st.error("sentence-transformers not found. Please install with: pip install sentence-transformers")
                return 70.0  # fallback value
            
            # Initialize model (only once)
            if not hasattr(self, '_model'):
                self._model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Calculate embeddings
            query_embedding = self._model.encode(query, convert_to_tensor=True)
            context_embedding = self._model.encode(context, convert_to_tensor=True)
            
            # Calculate similarity
            similarity = util.pytorch_cos_sim(query_embedding, context_embedding)
            return float(similarity[0][0] * 100)
        except Exception as e:
            st.warning(f"Error calculating retrieval accuracy: {str(e)}")
            return 70.0  # fallback value

    def analyze_response_quality(self, response: str, context: str) -> float:
        """Analyze the quality of the generated response"""
        try:
            # Convert response and context to string if they aren't already
            response = str(response) if response is not None else ""
            context = str(context) if context is not None else ""
            
            completeness_score = 0.0
            
            # Length check
            if len(response.split()) >= 50:
                completeness_score += 30.0
            
            # Citation check
            if any(marker in response.lower() for marker in 
                  ['according to', 'as stated in', 'the document']):
                completeness_score += 20.0
            
            # Structure check
            if len(response.split('\n')) > 1:
                completeness_score += 20.0
            
            # Context overlap check
            try:
                context_keywords = set(word.lower() for word in context.split())
                response_keywords = set(word.lower() for word in response.split())
                keyword_overlap = len(context_keywords.intersection(response_keywords))
                keyword_score = min(30.0, keyword_overlap * 2)
            except Exception as e:
                st.warning(f"Error in keyword analysis: {e}")
                keyword_score = 15.0  # fallback for keyword score
            
            return completeness_score + keyword_score
        except Exception as e:
            st.warning(f"Error analyzing response quality: {e}")
            return 75.0  # fallback value

    def calculate_verification_accuracy(self, verification_results: str) -> float:
        """Calculate accuracy based on verification results"""
        try:
            accuracy = 100.0
            
            error_indicators = {
                'incorrect': -25.0,
                'inconsistent': -20.0,
                'error': -15.0,
                'misleading': -10.0,
                'unclear': -5.0
            }
            
            positive_indicators = {
                'verified': 5.0,
                'accurate': 5.0,
                'correct': 5.0,
                'consistent': 5.0
            }
            
            for indicator, penalty in error_indicators.items():
                if indicator in verification_results.lower():
                    accuracy += penalty
            
            for indicator, bonus in positive_indicators.items():
                if indicator in verification_results.lower():
                    accuracy = min(100.0, accuracy + bonus)
            
            return max(0.0, accuracy)
        except Exception as e:
            st.warning(f"Error calculating verification accuracy: {e}")
            return 80.0

    def calculate_accuracies(self, 
                           context: str,
                           response: str,
                           verification_results: str,
                           query: str) -> Dict[str, float]:
        """Calculate all accuracy metrics"""
        try:
            st.write("Debug: Calculating accuracies...")
            
            retrieval_acc = self.calculate_retrieval_accuracy(context, query)
            st.write(f"Debug: Retrieval accuracy: {retrieval_acc:.2f}%")
            
            synthesis_acc = self.analyze_response_quality(response, context)
            st.write(f"Debug: Synthesis accuracy: {synthesis_acc:.2f}%")
            
            verification_acc = self.calculate_verification_accuracy(verification_results)
            st.write(f"Debug: Verification accuracy: {verification_acc:.2f}%")
            
            overall_acc = (
                retrieval_acc * 0.3 +
                synthesis_acc * 0.4 +
                verification_acc * 0.3
            )
            st.write(f"Debug: Overall accuracy: {overall_acc:.2f}%")
            
            return {
                "retrieval_accuracy": retrieval_acc,
                "synthesis_accuracy": synthesis_acc,
                "verification_accuracy": verification_acc,
                "overall_accuracy": overall_acc
            }
        except Exception as e:
            st.warning(f"Error calculating accuracies: {str(e)}")
            return {
                "retrieval_accuracy": 70.0,
                "synthesis_accuracy": 75.0,
                "verification_accuracy": 80.0,
                "overall_accuracy": 75.0
            }

    def display_accuracy_metrics(self):
        """Display detailed accuracy metrics"""
        if not self.query_history:
            return
        
        st.subheader("Accuracy Metrics")
        
        # Create metrics display
        acc_metrics = self.get_average_accuracy()
        cols = st.columns(4)
        
        cols[0].metric(
            "Retrieval Accuracy",
            f"{acc_metrics['avg_retrieval_acc']:.1f}%",
            help="Measures relevance of retrieved context"
        )
        
        cols[1].metric(
            "Synthesis Accuracy",
            f"{acc_metrics['avg_synthesis_acc']:.1f}%",
            help="Measures quality of initial response"
        )
        
        cols[2].metric(
            "Verification Accuracy",
            f"{acc_metrics['avg_verification_acc']:.1f}%",
            help="Measures accuracy of fact verification"
        )
        
        cols[3].metric(
            "Overall Accuracy",
            f"{acc_metrics['avg_overall_acc']:.1f}%",
            help="Combined accuracy score"
        )

def time_function(func):
    """Decorator to measure function execution time"""
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        execution_time = time.time() - start_time
        return result, execution_time
    return wrapper