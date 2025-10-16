#!/usr/bin/env python3
"""
📊 AI TALKBACK SYSTEM - COMPREHENSIVE BENCHMARK (scikit-learn version)
Uses scikit-learn, pandas, and seaborn for lightweight performance analysis
"""

import os
import sys
import time
import psutil
import json
import csv
from datetime import datetime
import numpy as np
from typing import Dict, List, Tuple
import threading
import logging
import pandas as pd
from collections import defaultdict

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Try to import lightweight visualization libraries
try:
    import seaborn as sns
    HAS_SEABORN = True
except ImportError:
    HAS_SEABORN = False

try:
    from sklearn.manifold import TSNE
    from sklearn.decomposition import PCA
    from sklearn.preprocessing import StandardScaler
    from sklearn.cluster import KMeans
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

try:
    import GPUtil
    HAS_GPU = True
except ImportError:
    HAS_GPU = False

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - BENCHMARK - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('benchmark_sklearn.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class SystemMonitor:
    """Monitor system resources during benchmark"""
    
    def __init__(self):
        self.cpu_readings = []
        self.memory_readings = []
        self.gpu_readings = []
        self.disk_readings = []
        self.timestamps = []
        self.monitoring = False
        self.monitor_thread = None
        
    def start_monitoring(self):
        """Start background monitoring"""
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        logging.info("🔍 System monitoring started")
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2)
        logging.info("🔍 System monitoring stopped")
    
    def _monitor_loop(self):
        """Background monitoring loop"""
        start_time = time.time()
        while self.monitoring:
            try:
                current_time = time.time() - start_time
                self.timestamps.append(current_time)
                
                # CPU usage
                cpu_percent = psutil.cpu_percent(interval=0.1)
                self.cpu_readings.append(cpu_percent)
                
                # Memory usage
                memory = psutil.virtual_memory()
                self.memory_readings.append(memory.percent)
                
                # GPU usage (if available)
                if HAS_GPU:
                    try:
                        gpus = GPUtil.getGPUs()
                        if gpus:
                            gpu_percent = gpus[0].load * 100
                            self.gpu_readings.append(gpu_percent)
                    except:
                        self.gpu_readings.append(0)
                else:
                    self.gpu_readings.append(0)
                
                # Disk I/O
                disk = psutil.disk_usage('/')
                self.disk_readings.append(disk.percent)
                
                time.sleep(0.5)  # Sample every 500ms
                
            except Exception as e:
                logging.error(f"Monitoring error: {e}")
                break
    
    def get_summary(self) -> Dict:
        """Get monitoring summary"""
        return {
            "cpu_avg": np.mean(self.cpu_readings) if self.cpu_readings else 0,
            "cpu_max": np.max(self.cpu_readings) if self.cpu_readings else 0,
            "cpu_std": np.std(self.cpu_readings) if self.cpu_readings else 0,
            "memory_avg": np.mean(self.memory_readings) if self.memory_readings else 0,
            "memory_max": np.max(self.memory_readings) if self.memory_readings else 0,
            "memory_std": np.std(self.memory_readings) if self.memory_readings else 0,
            "gpu_avg": np.mean(self.gpu_readings) if self.gpu_readings else 0,
            "gpu_max": np.max(self.gpu_readings) if self.gpu_readings else 0,
            "gpu_std": np.std(self.gpu_readings) if self.gpu_readings else 0,
            "samples": len(self.cpu_readings)
        }

class PerformanceAnalyzer:
    """Performance analysis using scikit-learn and statistical methods"""
    
    def __init__(self, results_data):
        self.results_data = results_data
        self.df = self._create_dataframe()
    
    def _create_dataframe(self) -> pd.DataFrame:
        """Create pandas DataFrame from results"""
        data = []
        for result in self.results_data:
            for query in result["queries"]:
                row = {
                    'iteration': result['iteration'],
                    'query': query['query'],
                    'response_time': query['response_time'],
                    'memory_used': query['memory_used'],
                    'success': query['success'],
                    'response_length': query['response_length'],
                    'cpu_avg': result['cpu_avg'],
                    'cpu_max': result['cpu_max'],
                    'memory_avg': result['memory_avg'],
                    'memory_max': result['memory_max'],
                    'gpu_avg': result['gpu_avg'],
                    'gpu_max': result['gpu_max']
                }
                data.append(row)
        return pd.DataFrame(data)
    
    def generate_statistical_summary(self):
        """Generate comprehensive statistical summary"""
        print("\n📈 STATISTICAL PERFORMANCE ANALYSIS")
        print("=" * 50)
        
        # Basic statistics
        print("📊 BASIC STATISTICS:")
        basic_stats = self.df[['response_time', 'memory_used', 'cpu_avg', 'memory_avg']].describe()
        print(basic_stats.round(3))
        
        # Performance by query type
        print("\n🔍 PERFORMANCE BY QUERY TYPE:")
        query_stats = self.df.groupby('query')['response_time'].agg([
            'count', 'mean', 'std', 'min', 'max'
        ]).round(3)
        print(query_stats)
        
        # Correlation analysis
        print("\n🔄 CORRELATION ANALYSIS:")
        numeric_cols = ['response_time', 'memory_used', 'cpu_avg', 'memory_avg', 'gpu_avg', 'response_length']
        correlation_matrix = self.df[numeric_cols].corr().round(3)
        print(correlation_matrix)
        
        # Performance trends across iterations
        print("\n📈 PERFORMANCE TRENDS:")
        iteration_trends = self.df.groupby('iteration').agg({
            'response_time': 'mean',
            'cpu_avg': 'mean',
            'memory_avg': 'mean'
        }).round(3)
        print(iteration_trends)
        
        return {
            'basic_stats': basic_stats,
            'query_stats': query_stats,
            'correlations': correlation_matrix,
            'trends': iteration_trends
        }
    
    def perform_cluster_analysis(self):
        """Perform cluster analysis on performance data"""
        if not HAS_SKLEARN:
            print("❌ scikit-learn not available for cluster analysis")
            return None
        
        try:
            # Prepare data for clustering
            features = self.df[['response_time', 'memory_used', 'cpu_avg', 'memory_avg']].copy()
            features = features.fillna(0)
            
            # Standardize features
            scaler = StandardScaler()
            features_scaled = scaler.fit_transform(features)
            
            # Perform K-means clustering
            kmeans = KMeans(n_clusters=3, random_state=42)
            clusters = kmeans.fit_predict(features_scaled)
            
            # Add clusters to dataframe
            self.df['performance_cluster'] = clusters
            
            # Analyze clusters
            cluster_analysis = self.df.groupby('performance_cluster').agg({
                'response_time': ['mean', 'std'],
                'memory_used': ['mean', 'std'],
                'query': 'count',
                'success': 'mean'
            }).round(3)
            
            print("\n🎯 PERFORMANCE CLUSTER ANALYSIS:")
            print("Clusters based on response time, memory usage, CPU, and memory")
            print(cluster_analysis)
            
            # Cluster interpretation
            cluster_interpretation = {
                0: "Low Performance - High resource usage, slow responses",
                1: "Medium Performance - Balanced resource usage",
                2: "High Performance - Low resource usage, fast responses"
            }
            
            print("\n🔍 CLUSTER INTERPRETATION:")
            for cluster_id, interpretation in cluster_interpretation.items():
                cluster_size = len(self.df[self.df['performance_cluster'] == cluster_id])
                print(f"  Cluster {cluster_id}: {interpretation} ({cluster_size} samples)")
            
            return cluster_analysis
            
        except Exception as e:
            logging.error(f"Cluster analysis failed: {e}")
            return None
    
    def generate_performance_report(self):
        """Generate comprehensive performance report"""
        stats = self.generate_statistical_summary()
        clusters = self.perform_cluster_analysis()
        
        # Performance scoring
        avg_response_time = self.df['response_time'].mean()
        success_rate = self.df['success'].mean()
        cpu_efficiency = 100 - self.df['cpu_avg'].mean()  # Lower CPU usage is better
        
        # Calculate performance score (0-100)
        time_score = max(0, 100 - (avg_response_time * 20))  # Penalize slow responses
        success_score = success_rate * 100
        efficiency_score = cpu_efficiency * 0.5  # CPU efficiency contributes 50% to efficiency
        
        overall_score = (time_score * 0.4 + success_score * 0.4 + efficiency_score * 0.2)
        
        print(f"\n🏅 OVERALL PERFORMANCE SCORE: {overall_score:.1f}/100")
        
        # Performance rating
        if overall_score >= 90:
            rating = "EXCELLENT 🏆"
            recommendation = "System is performing optimally"
        elif overall_score >= 80:
            rating = "GOOD 👍"
            recommendation = "Minor optimizations possible"
        elif overall_score >= 70:
            rating = "AVERAGE ⚠️"
            recommendation = "Consider performance tuning"
        else:
            rating = "NEEDS IMPROVEMENT 🐌"
            recommendation = "Significant optimizations needed"
        
        print(f"📈 PERFORMANCE RATING: {rating}")
        print(f"💡 RECOMMENDATION: {recommendation}")
        
        return {
            'overall_score': overall_score,
            'rating': rating,
            'recommendation': recommendation,
            'statistics': stats,
            'clusters': clusters
        }

class PerformanceBenchmark:
    """Comprehensive performance benchmarking with scikit-learn analysis"""
    
    def __init__(self):
        self.monitor = SystemMonitor()
        self.results = []
        self.test_queries = [
            "hello",
            "what time is it",
            "calculate 15 + 25",
            "tell me a joke",
            "what is python",
            "system info",
            "list files",
            "how are you",
            "random number between 1 and 100",
            "explain machine learning"
        ]
        
    def run_benchmark(self, num_iterations: int = 3):
        """Run comprehensive benchmark"""
        logging.info(f"🚀 Starting benchmark with {num_iterations} iterations")
        
        print("\n" + "="*80)
        print("🎯 AI TALKBACK SYSTEM - PERFORMANCE BENCHMARK (scikit-learn)")
        print("="*80)
        
        # System info
        self._print_system_info()
        
        # Start monitoring
        self.monitor.start_monitoring()
        
        try:
            for iteration in range(num_iterations):
                print(f"\n🔄 Iteration {iteration + 1}/{num_iterations}")
                print("-" * 50)
                
                iteration_results = self._run_single_iteration(iteration)
                self.results.append(iteration_results)
                
                # Print iteration summary
                self._print_iteration_summary(iteration_results)
                
                # Small delay between iterations
                if iteration < num_iterations - 1:
                    time.sleep(2)
                    
        finally:
            self.monitor.stop_monitoring()
        
        # Generate final report with scikit-learn analysis
        self._generate_advanced_report()
        
        # Save results
        self._save_results()
        
        return self.results
    
    def _run_single_iteration(self, iteration: int) -> Dict:
        """Run a single benchmark iteration"""
        iteration_results = {
            "iteration": iteration + 1,
            "timestamp": datetime.now().isoformat(),
            "queries": []
        }
        
        for i, query in enumerate(self.test_queries):
            print(f"  Testing: '{query}'")
            
            # Measure performance for this query
            start_time = time.time()
            start_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
            
            # Run the query through run.py
            result = self._run_query_through_system(query)
            
            end_time = time.time()
            end_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
            
            query_result = {
                "query": query,
                "response_time": end_time - start_time,
                "memory_used": end_memory - start_memory,
                "success": result is not None,
                "response_length": len(result) if result else 0
            }
            
            iteration_results["queries"].append(query_result)
            
            # Small delay between queries
            time.sleep(0.5)
        
        # Add system metrics for this iteration
        iteration_results.update(self.monitor.get_summary())
        
        return iteration_results
    
    def _run_query_through_system(self, query: str) -> str:
        """Run a query through the AI system"""
        try:
            # Import and initialize the system components
            from model_loader import ModelLoader
            from assistant import AIAssistant
            from generator import HybridGenerator
            from spelling_corrector import AdvancedSpellingCorrector
            from function_executor import FunctionExecutor
            from trainer import ModelTrainer
            
            # Initialize system (cached for performance)
            if not hasattr(self, '_assistant'):
                model_loader = ModelLoader("models/Prodigy_model.pth")
                generator = HybridGenerator()
                spelling_corrector = AdvancedSpellingCorrector()
                function_executor = FunctionExecutor()
                trainer = ModelTrainer()
                
                self._assistant = AIAssistant("benchmark_memory.json", model_loader)
                self._assistant.generator = generator
                self._assistant.spelling_corrector = spelling_corrector
                self._assistant.function_executor = function_executor
                self._assistant.trainer = trainer
            
            # Process the query
            response = self._assistant.process_query(query)
            return response
            
        except Exception as e:
            logging.error(f"Query execution failed: {e}")
            return f"Error: {str(e)}"
    
    def _print_system_info(self):
        """Print system information"""
        print("🖥️  SYSTEM INFORMATION:")
        print(f"  CPU Cores: {psutil.cpu_count()} (Physical: {psutil.cpu_count(logical=False)})")
        print(f"  Total Memory: {psutil.virtual_memory().total / 1024 / 1024 / 1024:.1f} GB")
        print(f"  Python: {sys.version}")
        print(f"  Platform: {sys.platform}")
        print(f"  pandas: {pd.__version__}")
        print(f"  numpy: {np.__version__}")
        print(f"  scikit-learn: {'Available' if HAS_SKLEARN else 'Not available'}")
        print(f"  seaborn: {'Available' if HAS_SEABORN else 'Not available'}")
    
    def _print_iteration_summary(self, iteration_results: Dict):
        """Print iteration summary"""
        queries = iteration_results["queries"]
        avg_response_time = np.mean([q["response_time"] for q in queries])
        success_rate = (sum(1 for q in queries if q["success"]) / len(queries)) * 100
        
        print(f"  📊 Iteration Summary:")
        print(f"    Average Response Time: {avg_response_time:.3f}s")
        print(f"    Success Rate: {success_rate:.1f}%")
        print(f"    CPU Usage: {iteration_results['cpu_avg']:.1f}% ± {iteration_results['cpu_std']:.1f}%")
        print(f"    Memory Usage: {iteration_results['memory_avg']:.1f}% ± {iteration_results['memory_std']:.1f}%")
        if HAS_GPU:
            print(f"    GPU Usage: {iteration_results['gpu_avg']:.1f}% ± {iteration_results['gpu_std']:.1f}%")
    
    def _generate_advanced_report(self):
        """Generate advanced report using scikit-learn and statistical analysis"""
        print("\n" + "="*80)
        print("📈 ADVANCED PERFORMANCE ANALYSIS")
        print("="*80)
        
        # Create analyzer and generate reports
        analyzer = PerformanceAnalyzer(self.results)
        report = analyzer.generate_performance_report()
        
        # Generate visualizations if seaborn is available
        if HAS_SEABORN:
            self._generate_seaborn_visualizations(analyzer.df)
        
        # Print detailed findings
        self._print_detailed_insights(analyzer.df, report)
    
    def _generate_seaborn_visualizations(self, df: pd.DataFrame):
        """Generate visualizations using seaborn"""
        try:
            import seaborn as sns
            import matplotlib.pyplot as plt
            
            # Set style
            sns.set_theme(style="whitegrid")
            
            # Create plots directory
            os.makedirs("benchmark_plots_sklearn", exist_ok=True)
            
            # 1. Response Time Distribution by Query Type
            plt.figure(figsize=(12, 6))
            plt.subplot(1, 2, 1)
            sns.boxplot(data=df, x='query', y='response_time')
            plt.xticks(rotation=45, ha='right')
            plt.title('Response Time Distribution by Query Type')
            plt.tight_layout()
            
            plt.subplot(1, 2, 2)
            sns.scatterplot(data=df, x='response_time', y='memory_used', hue='success')
            plt.title('Response Time vs Memory Usage')
            plt.tight_layout()
            
            plt.savefig('benchmark_plots_sklearn/performance_distribution.png', dpi=150, bbox_inches='tight')
            plt.close()
            
            # 2. Resource Usage Over Iterations
            plt.figure(figsize=(10, 6))
            iteration_metrics = df.groupby('iteration')[['cpu_avg', 'memory_avg', 'gpu_avg']].mean().reset_index()
            melted_metrics = iteration_metrics.melt(id_vars=['iteration'], 
                                                  value_vars=['cpu_avg', 'memory_avg', 'gpu_avg'],
                                                  var_name='resource', value_name='usage')
            
            sns.lineplot(data=melted_metrics, x='iteration', y='usage', hue='resource', marker='o')
            plt.title('Resource Usage Trends Across Iterations')
            plt.ylabel('Usage Percentage (%)')
            plt.savefig('benchmark_plots_sklearn/resource_trends.png', dpi=150, bbox_inches='tight')
            plt.close()
            
            # 3. Correlation Heatmap
            plt.figure(figsize=(8, 6))
            numeric_cols = ['response_time', 'memory_used', 'cpu_avg', 'memory_avg', 'gpu_avg', 'response_length']
            correlation_matrix = df[numeric_cols].corr()
            sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0)
            plt.title('Performance Metrics Correlation Heatmap')
            plt.tight_layout()
            plt.savefig('benchmark_plots_sklearn/correlation_heatmap.png', dpi=150, bbox_inches='tight')
            plt.close()
            
            print(f"📊 Seaborn visualizations saved to: benchmark_plots_sklearn/")
            
        except Exception as e:
            logging.error(f"Seaborn visualization failed: {e}")
            print(f"❌ Could not generate seaborn plots: {e}")
    
    def _print_detailed_insights(self, df: pd.DataFrame, report: Dict):
        """Print detailed performance insights"""
        print("\n🔍 DETAILED PERFORMANCE INSIGHTS:")
        print("-" * 40)
        
        # Top performing queries
        fast_queries = df.groupby('query')['response_time'].mean().nsmallest(3)
        print(f"🚀 Fastest Queries:")
        for query, time in fast_queries.items():
            print(f"   {query}: {time:.3f}s")
        
        # Slow performing queries
        slow_queries = df.groupby('query')['response_time'].mean().nlargest(3)
        print(f"🐌 Slowest Queries:")
        for query, time in slow_queries.items():
            print(f"   {query}: {time:.3f}s")
        
        # Resource efficiency
        print(f"⚡ Resource Efficiency:")
        cpu_efficiency = 100 - df['cpu_avg'].mean()
        memory_efficiency = 100 - df['memory_avg'].mean()
        print(f"   CPU Efficiency: {cpu_efficiency:.1f}%")
        print(f"   Memory Efficiency: {memory_efficiency:.1f}%")
        
        # Stability analysis (coefficient of variation)
        response_time_cv = (df['response_time'].std() / df['response_time'].mean()) * 100
        print(f"📈 Performance Stability:")
        print(f"   Response Time CV: {response_time_cv:.1f}% (lower is better)")
        
        if response_time_cv < 20:
            stability = "Excellent"
        elif response_time_cv < 40:
            stability = "Good"
        elif response_time_cv < 60:
            stability = "Moderate"
        else:
            stability = "Poor"
        
        print(f"   Stability Rating: {stability}")
    
    def _save_results(self):
        """Save results to files"""
        # Save to JSON
        output = {
            "benchmark_info": {
                "timestamp": datetime.now().isoformat(),
                "iterations": len(self.results),
                "queries_per_iteration": len(self.test_queries),
                "analysis_method": "scikit-learn_statistical"
            },
            "results": self.results
        }
        
        with open("benchmark_results_sklearn.json", "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        
        # Save to CSV with additional metrics
        if HAS_SKLEARN:
            analyzer = PerformanceAnalyzer(self.results)
            analyzer.df.to_csv("benchmark_results_sklearn.csv", index=False)
        else:
            # Basic CSV without clustering
            with open("benchmark_results_sklearn.csv", "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "iteration", "query", "response_time", "memory_used_mb", 
                    "success", "response_length", "cpu_avg", "cpu_max",
                    "memory_avg", "memory_max", "gpu_avg", "gpu_max"
                ])
                
                for result in self.results:
                    for query_result in result["queries"]:
                        writer.writerow([
                            result["iteration"],
                            query_result["query"],
                            query_result["response_time"],
                            query_result["memory_used"],
                            query_result["success"],
                            query_result["response_length"],
                            result["cpu_avg"],
                            result["cpu_max"],
                            result["memory_avg"],
                            result["memory_max"],
                            result["gpu_avg"],
                            result["gpu_max"]
                        ])
        
        print(f"💾 Results saved to: benchmark_results_sklearn.json, benchmark_results_sklearn.csv")

def main():
    """Main benchmark function"""
    print("📊 AI Talkback System - Performance Benchmark (scikit-learn)")
    print("=" * 60)
    
    # Check for required packages
    try:
        import pandas as pd
    except ImportError:
        print("❌ pandas is required. Install with: pip install pandas")
        return
    
    try:
        import numpy as np
    except ImportError:
        print("❌ numpy is required. Install with: pip install numpy")
        return
    
    # Get benchmark parameters
    try:
        iterations = int(input("Enter number of iterations (default 3): ") or "3")
        if iterations < 1:
            iterations = 3
    except ValueError:
        iterations = 3
    
    # Run benchmark
    benchmark = PerformanceBenchmark()
    
    try:
        results = benchmark.run_benchmark(iterations)
        print(f"\n✅ Benchmark completed successfully!")
        
    except KeyboardInterrupt:
        print("\n⏹️  Benchmark interrupted by user")
    except Exception as e:
        print(f"\n❌ Benchmark failed: {e}")
        logging.error(f"Benchmark failed: {e}")

if __name__ == "__main__":
    main()