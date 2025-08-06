#!/usr/bin/env python3
"""
优化的测试运行器
整合了原有的多个运行器功能，提供统一的测试执行接口
"""

import os
import sys
import argparse
import subprocess
import threading
import time
from pathlib import Path
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils.logger import get_logger
from utils.common_helpers import DateTimeHelper, PerformanceHelper

logger = get_logger(__name__)

class TestRunner:
    """优化的测试运行器类"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.reports_dir = self.project_root / "reports"
        self.test_results = {}
        
    def setup_environment(self):
        """设置测试环境"""
        # 创建报告目录
        directories = [
            self.reports_dir,
            self.reports_dir / "html",
            self.reports_dir / "allure-results",
            self.reports_dir / "allure-report",
            self.reports_dir / "screenshots",
            self.reports_dir / "logs"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            
        logger.info("Test environment setup completed")
    
    def clean_old_reports(self):
        """清理旧的测试报告"""
        try:
            import shutil
            
            # 清理目录但保留目录结构
            for subdir in ["html", "allure-results", "allure-report", "screenshots"]:
                target_dir = self.reports_dir / subdir
                if target_dir.exists():
                    shutil.rmtree(target_dir)
                    target_dir.mkdir(parents=True, exist_ok=True)
                    
            logger.info("Old reports cleaned successfully")
        except Exception as e:
            logger.warning(f"Failed to clean old reports: {e}")
    
    def check_dependencies(self) -> bool:
        """检查必要的依赖"""
        required_packages = [
            "pytest", "selenium", "requests", "appium-python-client",
            "pytest-html", "pytest-xdist", "allure-pytest"
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package.replace("-", "_"))
            except ImportError:
                missing_packages.append(package)
        
        if missing_packages:
            logger.error(f"Missing required packages: {missing_packages}")
            logger.info("Install missing packages with: pip install " + " ".join(missing_packages))
            return False
        
        return True
    
    def build_pytest_command(self, args) -> List[str]:
        """构建pytest命令"""
        cmd = ["python", "-m", "pytest"]
        
        # 测试路径
        if args.test_type == "api":
            cmd.append("tests/api/")
        elif args.test_type == "web":
            cmd.append("tests/web/")
        elif args.test_type == "mobile":
            cmd.append("tests/mobile/")
        elif args.test_type == "all":
            cmd.append("tests/")
        else:
            cmd.append(args.test_type)  # 自定义路径
        
        # 标记过滤
        if args.markers:
            cmd.extend(["-m", args.markers])
        
        # 环境配置
        if args.env:
            cmd.extend(["--env", args.env])
        
        # 浏览器配置
        if args.browser:
            cmd.extend(["--browser", args.browser])
        
        # 无头模式
        if args.headless:
            cmd.append("--headless")
        
        # 移动端配置
        if args.platform:
            cmd.extend(["--platform", args.platform])
        
        # 并行执行
        if args.parallel and args.parallel > 1:
            cmd.extend(["-n", str(args.parallel)])
        
        # 失败重试
        if args.reruns and args.reruns > 0:
            cmd.extend(["--reruns", str(args.reruns)])
        
        # 最大失败数
        if args.maxfail and args.maxfail > 0:
            cmd.extend(["--maxfail", str(args.maxfail)])
        
        # 超时设置
        if args.timeout and args.timeout > 0:
            cmd.extend(["--timeout", str(args.timeout)])
        
        # 详细输出
        if args.verbose:
            cmd.append("-v")
        
        # 报告生成
        timestamp = DateTimeHelper.get_current_timestamp("%Y%m%d_%H%M%S")
        
        if args.html_report:
            html_report = self.reports_dir / "html" / f"report_{timestamp}.html"
            cmd.extend(["--html", str(html_report), "--self-contained-html"])
        
        if args.allure_report:
            allure_results = self.reports_dir / "allure-results"
            cmd.extend(["--alluredir", str(allure_results)])
        
        if args.junit_report:
            junit_report = self.reports_dir / f"junit_{timestamp}.xml"
            cmd.extend(["--junitxml", str(junit_report)])
        
        return cmd
    
    def run_single_test_suite(self, test_type: str, args) -> Dict:
        """运行单个测试套件"""
        logger.info(f"Starting {test_type} tests...")
        start_time = time.time()
        
        # 临时修改args.test_type
        original_test_type = args.test_type
        args.test_type = test_type
        
        try:
            cmd = self.build_pytest_command(args)
            logger.info(f"Executing command: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=args.timeout * 60 if args.timeout else None
            )
            
            end_time = time.time()
            execution_time = end_time - start_time
            
            test_result = {
                'test_type': test_type,
                'return_code': result.returncode,
                'execution_time': execution_time,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'success': result.returncode == 0
            }
            
            if test_result['success']:
                logger.info(f"{test_type} tests completed successfully in {execution_time:.2f}s")
            else:
                logger.error(f"{test_type} tests failed with return code {result.returncode}")
                logger.error(f"Error output: {result.stderr}")
            
            return test_result
            
        except subprocess.TimeoutExpired:
            logger.error(f"{test_type} tests timed out")
            return {
                'test_type': test_type,
                'return_code': -1,
                'execution_time': args.timeout * 60 if args.timeout else 0,
                'stdout': '',
                'stderr': 'Test execution timed out',
                'success': False
            }
        except Exception as e:
            logger.error(f"Error running {test_type} tests: {e}")
            return {
                'test_type': test_type,
                'return_code': -1,
                'execution_time': 0,
                'stdout': '',
                'stderr': str(e),
                'success': False
            }
        finally:
            # 恢复原始test_type
            args.test_type = original_test_type
    
    def run_sequential_tests(self, test_types: List[str], args) -> Dict:
        """顺序运行测试"""
        logger.info(f"Running tests sequentially: {' -> '.join(test_types)}")
        
        results = {}
        total_start_time = time.time()
        
        for test_type in test_types:
            result = self.run_single_test_suite(test_type, args)
            results[test_type] = result
            
            # 如果测试失败且设置了在失败时停止
            if not result['success'] and args.stop_on_failure:
                logger.warning(f"Stopping execution due to {test_type} test failure")
                break
        
        total_time = time.time() - total_start_time
        results['total_execution_time'] = total_time
        
        return results
    
    def run_parallel_tests(self, test_types: List[str], args) -> Dict:
        """并行运行测试"""
        logger.info(f"Running tests in parallel: {', '.join(test_types)}")
        
        results = {}
        total_start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=len(test_types)) as executor:
            # 提交所有测试任务
            future_to_test_type = {
                executor.submit(self.run_single_test_suite, test_type, args): test_type
                for test_type in test_types
            }
            
            # 收集结果
            for future in as_completed(future_to_test_type):
                test_type = future_to_test_type[future]
                try:
                    result = future.result()
                    results[test_type] = result
                except Exception as e:
                    logger.error(f"Error in {test_type} test execution: {e}")
                    results[test_type] = {
                        'test_type': test_type,
                        'return_code': -1,
                        'execution_time': 0,
                        'stdout': '',
                        'stderr': str(e),
                        'success': False
                    }
        
        total_time = time.time() - total_start_time
        results['total_execution_time'] = total_time
        
        return results
    
    def generate_allure_report(self):
        """生成Allure报告"""
        try:
            allure_results = self.reports_dir / "allure-results"
            allure_report = self.reports_dir / "allure-report"
            
            if not allure_results.exists() or not any(allure_results.iterdir()):
                logger.warning("No Allure results found, skipping report generation")
                return False
            
            cmd = ["allure", "generate", str(allure_results), "-o", str(allure_report), "--clean"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Allure report generated: {allure_report}")
                return True
            else:
                logger.error(f"Failed to generate Allure report: {result.stderr}")
                return False
                
        except FileNotFoundError:
            logger.warning("Allure command not found. Install Allure to generate reports.")
            return False
        except Exception as e:
            logger.error(f"Error generating Allure report: {e}")
            return False
    
    def print_summary(self, results: Dict):
        """打印测试结果摘要"""
        print("\n" + "="*80)
        print("TEST EXECUTION SUMMARY")
        print("="*80)
        
        total_time = results.get('total_execution_time', 0)
        print(f"Total Execution Time: {total_time:.2f} seconds")
        print()
        
        success_count = 0
        failure_count = 0
        
        for test_type, result in results.items():
            if test_type == 'total_execution_time':
                continue
                
            status = "✅ PASSED" if result['success'] else "❌ FAILED"
            execution_time = result['execution_time']
            
            print(f"{test_type.upper():12} | {status} | {execution_time:.2f}s")
            
            if result['success']:
                success_count += 1
            else:
                failure_count += 1
                if result['stderr']:
                    print(f"             Error: {result['stderr'][:100]}...")
        
        print()
        print(f"Summary: {success_count} passed, {failure_count} failed")
        
        if failure_count == 0:
            print("🎉 All tests passed successfully!")
        else:
            print("⚠️  Some tests failed. Check the detailed logs above.")
        
        print("="*80)
    
    def run(self, args):
        """主运行方法"""
        logger.info("Starting optimized test runner...")
        
        # 检查依赖
        if not self.check_dependencies():
            return 1
        
        # 设置环境
        self.setup_environment()
        
        # 清理旧报告
        if args.clean:
            self.clean_old_reports()
        
        # 确定要运行的测试类型
        if args.test_type == "ordered":
            test_types = ["api", "web", "mobile"]
            results = self.run_sequential_tests(test_types, args)
        elif args.test_type == "parallel_mobile":
            test_types = ["mobile"]
            # 为移动端并行测试设置特殊参数
            args.platform = "android,ios"
            results = self.run_parallel_tests(test_types, args)
        elif args.execution_mode == "parallel" and args.test_type == "all":
            test_types = ["api", "web", "mobile"]
            results = self.run_parallel_tests(test_types, args)
        else:
            # 单个测试套件或自定义路径
            results = {args.test_type: self.run_single_test_suite(args.test_type, args)}
            results['total_execution_time'] = results[args.test_type]['execution_time']
        
        # 生成Allure报告
        if args.allure_report:
            self.generate_allure_report()
        
        # 打印摘要
        self.print_summary(results)
        
        # 返回退出码
        failed_tests = [k for k, v in results.items() if k != 'total_execution_time' and not v['success']]
        return 1 if failed_tests else 0

def create_parser():
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description="优化的QA自动化测试运行器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python run_tests_optimized.py --test-type api --env staging
  python run_tests_optimized.py --test-type all --parallel --html-report
  python run_tests_optimized.py --test-type ordered --allure-report
  python run_tests_optimized.py --test-type mobile --platform android,ios --execution-mode parallel
        """
    )
    
    # 基本参数
    parser.add_argument(
        "--test-type", 
        choices=["api", "web", "mobile", "all", "ordered", "parallel_mobile"],
        default="all",
        help="测试类型 (默认: all)"
    )
    
    parser.add_argument(
        "--execution-mode",
        choices=["sequential", "parallel"],
        default="sequential",
        help="执行模式 (默认: sequential)"
    )
    
    # 环境配置
    parser.add_argument("--env", help="测试环境 (dev/staging/prod)")
    parser.add_argument("--browser", default="chrome", help="浏览器类型 (默认: chrome)")
    parser.add_argument("--headless", action="store_true", help="无头模式运行")
    parser.add_argument("--platform", help="移动端平台 (android/ios/android,ios)")
    
    # 执行配置
    parser.add_argument("--parallel", type=int, help="并行执行的进程数")
    parser.add_argument("--reruns", type=int, default=0, help="失败重试次数")
    parser.add_argument("--maxfail", type=int, help="最大失败数")
    parser.add_argument("--timeout", type=int, help="单个测试超时时间(分钟)")
    parser.add_argument("--stop-on-failure", action="store_true", help="遇到失败时停止执行")
    
    # 过滤配置
    parser.add_argument("--markers", help="pytest标记过滤 (如: smoke, regression)")
    
    # 报告配置
    parser.add_argument("--html-report", action="store_true", help="生成HTML报告")
    parser.add_argument("--allure-report", action="store_true", help="生成Allure报告")
    parser.add_argument("--junit-report", action="store_true", help="生成JUnit XML报告")
    
    # 其他配置
    parser.add_argument("--verbose", "-v", action="store_true", help="详细输出")
    parser.add_argument("--clean", action="store_true", help="清理旧的测试报告")
    
    return parser

def main():
    """主函数"""
    parser = create_parser()
    args = parser.parse_args()
    
    runner = TestRunner()
    exit_code = runner.run(args)
    
    sys.exit(exit_code)

if __name__ == "__main__":
    main()