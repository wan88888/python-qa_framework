#!/usr/bin/env python3
"""
测试运行脚本
提供便捷的命令行接口来运行不同类型的测试
"""

import argparse
import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """
    运行命令并处理结果
    
    Args:
        command (list): 要执行的命令
        description (str): 命令描述
    
    Returns:
        int: 命令退出码
    """
    print(f"\n{'='*60}")
    print(f"执行: {description}")
    print(f"命令: {' '.join(command)}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(command, check=False)
        return result.returncode
    except KeyboardInterrupt:
        print("\n测试被用户中断")
        return 1
    except Exception as e:
        print(f"执行命令时出错: {e}")
        return 1

def check_dependencies():
    """
    检查必要的依赖是否已安装
    
    Returns:
        bool: 依赖检查是否通过
    """
    print("检查依赖...")
    
    required_packages = ['pytest', 'selenium', 'requests', 'appium-python-client']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"缺少以下依赖包: {', '.join(missing_packages)}")
        print("请运行: pip install -r requirements.txt")
        return False
    
    print("依赖检查通过 ✓")
    return True

def setup_environment():
    """
    设置测试环境
    """
    # 创建必要的目录
    directories = [
        'reports/html',
        'reports/allure',
        'reports/screenshots',
        'logs'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    print("环境设置完成 ✓")

def main():
    parser = argparse.ArgumentParser(
        description='QA 自动化测试框架运行脚本',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python run_tests.py --web --smoke                    # 运行 Web 冒烟测试
  python run_tests.py --api --env=staging             # 在 staging 环境运行 API 测试
  python run_tests.py --mobile --parallel=4           # 并行运行移动端测试
  python run_tests.py --all --html --allure           # 运行所有测试并生成报告
  python run_tests.py --web --browser=firefox --headless  # 无头模式运行 Firefox 测试
        """
    )
    
    # 测试类型选择
    test_group = parser.add_argument_group('测试类型')
    test_group.add_argument('--web', action='store_true', help='运行 Web 测试')
    test_group.add_argument('--api', action='store_true', help='运行 API 测试')
    test_group.add_argument('--mobile', action='store_true', help='运行移动端测试')
    test_group.add_argument('--all', action='store_true', help='运行所有测试')
    
    # 测试标记
    marker_group = parser.add_argument_group('测试标记')
    marker_group.add_argument('--smoke', action='store_true', help='只运行冒烟测试')
    marker_group.add_argument('--regression', action='store_true', help='只运行回归测试')
    marker_group.add_argument('--critical', action='store_true', help='只运行关键测试')
    marker_group.add_argument('--slow', action='store_true', help='只运行慢速测试')
    
    # 环境配置
    env_group = parser.add_argument_group('环境配置')
    env_group.add_argument('--env', choices=['dev', 'staging', 'prod'], 
                          default='dev', help='测试环境 (默认: dev)')
    env_group.add_argument('--browser', choices=['chrome', 'firefox', 'safari', 'edge'], 
                          default='chrome', help='浏览器类型 (默认: chrome)')
    env_group.add_argument('--headless', action='store_true', help='无头模式运行浏览器')
    env_group.add_argument('--platform', choices=['android', 'ios'], 
                          default='android', help='移动平台 (默认: android)')
    
    # 执行选项
    exec_group = parser.add_argument_group('执行选项')
    exec_group.add_argument('--parallel', type=int, metavar='N', 
                           help='并行执行测试 (指定进程数)')
    exec_group.add_argument('--reruns', type=int, default=0, metavar='N',
                           help='失败重试次数 (默认: 0)')
    exec_group.add_argument('--maxfail', type=int, metavar='N',
                           help='最大失败数后停止测试')
    exec_group.add_argument('--timeout', type=int, default=300, metavar='SECONDS',
                           help='单个测试超时时间 (默认: 300秒)')
    
    # 报告选项
    report_group = parser.add_argument_group('报告选项')
    report_group.add_argument('--html', action='store_true', help='生成 HTML 报告')
    report_group.add_argument('--allure', action='store_true', help='生成 Allure 报告')
    report_group.add_argument('--junit', action='store_true', help='生成 JUnit XML 报告')
    
    # 调试选项
    debug_group = parser.add_argument_group('调试选项')
    debug_group.add_argument('--verbose', '-v', action='count', default=0,
                            help='详细输出 (可重复使用增加详细程度)')
    debug_group.add_argument('--debug', action='store_true', help='启用调试模式')
    debug_group.add_argument('--capture', choices=['no', 'sys', 'fd'], default='sys',
                            help='输出捕获模式 (默认: sys)')
    debug_group.add_argument('--lf', action='store_true', help='只运行上次失败的测试')
    debug_group.add_argument('--ff', action='store_true', help='先运行失败的测试')
    
    # 其他选项
    other_group = parser.add_argument_group('其他选项')
    other_group.add_argument('--check-deps', action='store_true', help='检查依赖并退出')
    other_group.add_argument('--setup-only', action='store_true', help='只设置环境不运行测试')
    other_group.add_argument('--dry-run', action='store_true', help='显示将要执行的命令但不运行')
    
    args = parser.parse_args()
    
    # 检查依赖
    if args.check_deps:
        sys.exit(0 if check_dependencies() else 1)
    
    if not check_dependencies():
        sys.exit(1)
    
    # 设置环境
    setup_environment()
    
    if args.setup_only:
        print("环境设置完成")
        sys.exit(0)
    
    # 构建 pytest 命令
    cmd = ['python', '-m', 'pytest']
    
    # 确定测试目录
    test_paths = []
    if args.web or args.all:
        test_paths.append('tests/web/')
    if args.api or args.all:
        test_paths.append('tests/api/')
    if args.mobile or args.all:
        test_paths.append('tests/mobile/')
    
    if not test_paths:
        print("错误: 请指定至少一种测试类型 (--web, --api, --mobile, 或 --all)")
        sys.exit(1)
    
    cmd.extend(test_paths)
    
    # 添加标记
    markers = []
    if args.smoke:
        markers.append('smoke')
    if args.regression:
        markers.append('regression')
    if args.critical:
        markers.append('critical')
    if args.slow:
        markers.append('slow')
    
    if markers:
        cmd.extend(['-m', ' or '.join(markers)])
    
    # 添加环境参数
    cmd.extend(['--env', args.env])
    cmd.extend(['--browser', args.browser])
    
    if args.headless:
        cmd.append('--headless')
    
    if args.mobile or args.all:
        cmd.extend(['--platform', args.platform])
        cmd.append('--mobile')
    
    # 添加执行选项
    if args.parallel:
        cmd.extend(['-n', str(args.parallel)])
    
    if args.reruns > 0:
        cmd.extend(['--reruns', str(args.reruns)])
    
    if args.maxfail:
        cmd.extend(['--maxfail', str(args.maxfail)])
    
    cmd.extend(['--timeout', str(args.timeout)])
    
    # 添加报告选项
    if args.html:
        cmd.extend(['--html', 'reports/html/report.html', '--self-contained-html'])
    
    if args.allure:
        cmd.extend(['--alluredir', 'reports/allure'])
    
    if args.junit:
        cmd.extend(['--junit-xml', 'reports/junit.xml'])
    
    # 添加调试选项
    if args.verbose > 0:
        cmd.append('-' + 'v' * min(args.verbose, 3))
    
    if args.debug:
        cmd.extend(['--log-cli-level', 'DEBUG', '-s'])
    
    cmd.extend(['--capture', args.capture])
    
    if args.lf:
        cmd.append('--lf')
    
    if args.ff:
        cmd.append('--ff')
    
    # 显示或执行命令
    if args.dry_run:
        print("将要执行的命令:")
        print(' '.join(cmd))
        sys.exit(0)
    
    # 执行测试
    exit_code = run_command(cmd, "运行自动化测试")
    
    # 生成 Allure 报告
    if args.allure and exit_code == 0:
        print("\n生成 Allure 报告...")
        allure_cmd = ['allure', 'generate', 'reports/allure', '-o', 'reports/allure-report', '--clean']
        allure_exit_code = run_command(allure_cmd, "生成 Allure 报告")
        
        if allure_exit_code == 0:
            print("\nAllure 报告已生成到: reports/allure-report/")
            print("要查看报告，请运行: allure open reports/allure-report/")
    
    # 显示报告位置
    if exit_code == 0:
        print("\n" + "="*60)
        print("测试完成! 📊")
        print("="*60)
        
        if args.html:
            print(f"HTML 报告: {os.path.abspath('reports/html/report.html')}")
        
        if args.allure:
            print(f"Allure 数据: {os.path.abspath('reports/allure')}")
        
        if args.junit:
            print(f"JUnit 报告: {os.path.abspath('reports/junit.xml')}")
        
        print(f"截图目录: {os.path.abspath('reports/screenshots')}")
        print(f"日志文件: {os.path.abspath('logs')}")
    else:
        print("\n❌ 测试执行失败")
    
    sys.exit(exit_code)

if __name__ == '__main__':
    main()