#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
有序测试执行脚本
按照 API -> Web -> Mobile 的顺序执行测试
每次执行前清理旧的测试报告
"""

import os
import shutil
import subprocess
import sys
import time
from datetime import datetime

def clean_reports():
    """清理旧的测试报告"""
    print("🧹 清理旧的测试报告...")
    
    # 需要清理的目录列表
    report_dirs = [
        "reports/html",
        "reports/allure", 
        "reports/allure-report",
        "reports/screenshots"
    ]
    
    for report_dir in report_dirs:
        if os.path.exists(report_dir):
            try:
                shutil.rmtree(report_dir)
                print(f"  ✅ 已清理: {report_dir}")
            except Exception as e:
                print(f"  ❌ 清理失败 {report_dir}: {e}")
    
    # 重新创建必要的目录
    os.makedirs("reports/html", exist_ok=True)
    os.makedirs("reports/allure", exist_ok=True)
    os.makedirs("reports/screenshots", exist_ok=True)
    print("  ✅ 重新创建报告目录")

def run_test_suite(test_path, test_name, additional_args=None):
    """运行指定的测试套件"""
    print(f"\n🚀 开始执行 {test_name} 测试...")
    start_time = time.time()
    
    # 构建pytest命令
    cmd = [
        "pytest", 
        test_path,
        "-v",
        "--html=reports/html/test_report.html",
        "--self-contained-html",
        "--alluredir=reports/allure"
    ]
    
    # 添加额外参数
    if additional_args:
        cmd.extend(additional_args)
    
    try:
        # 执行测试
        result = subprocess.run(cmd, capture_output=True, text=True)
        duration = time.time() - start_time
        
        if result.returncode == 0:
            print(f"  ✅ {test_name} 测试通过 (耗时: {duration:.2f}秒)")
            return True, duration
        else:
            print(f"  ❌ {test_name} 测试失败 (耗时: {duration:.2f}秒)")
            print(f"  错误输出: {result.stderr}")
            return False, duration
            
    except Exception as e:
        duration = time.time() - start_time
        print(f"  ❌ {test_name} 测试执行异常: {e}")
        return False, duration

def generate_final_report():
    """生成最终的Allure报告"""
    print("\n📊 生成最终测试报告...")
    try:
        subprocess.run([
            "allure", "generate", "reports/allure", 
            "-o", "reports/allure-report", "--clean"
        ], check=True)
        print("  ✅ Allure报告生成成功")
        return True
    except Exception as e:
        print(f"  ❌ Allure报告生成失败: {e}")
        return False

def main():
    """主函数 - 按顺序执行测试"""
    print("="*60)
    print("🎯 有序测试执行器")
    print(f"📅 执行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("📋 执行顺序: API -> Web -> Mobile")
    print("="*60)
    
    # 清理旧报告
    clean_reports()
    
    # 测试执行计划
    test_plan = [
        {
            "path": "tests/api/",
            "name": "API",
            "args": None
        },
        {
            "path": "tests/web/", 
            "name": "Web",
            "args": None
        },
        {
            "path": "tests/mobile/",
            "name": "Mobile", 
            "args": ["--mobile"]
        }
    ]
    
    # 执行结果统计
    results = []
    total_start_time = time.time()
    
    # 按顺序执行测试
    for test_config in test_plan:
        success, duration = run_test_suite(
            test_config["path"],
            test_config["name"],
            test_config["args"]
        )
        results.append({
            "name": test_config["name"],
            "success": success,
            "duration": duration
        })
        
        # 如果测试失败，询问是否继续
        if not success:
            print(f"\n⚠️  {test_config['name']} 测试失败，是否继续执行后续测试？")
            choice = input("输入 'y' 继续，其他任意键退出: ").lower()
            if choice != 'y':
                print("❌ 用户选择退出测试执行")
                break
    
    # 生成最终报告
    generate_final_report()
    
    # 输出执行总结
    total_duration = time.time() - total_start_time
    print("\n" + "="*60)
    print("📊 测试执行总结")
    print("="*60)
    
    passed_count = sum(1 for r in results if r["success"])
    total_count = len(results)
    
    for result in results:
        status = "✅ 通过" if result["success"] else "❌ 失败"
        print(f"  {result['name']:8} 测试: {status} (耗时: {result['duration']:.2f}秒)")
    
    print(f"\n📈 总体结果: {passed_count}/{total_count} 通过")
    print(f"⏱️  总耗时: {total_duration:.2f}秒")
    print(f"📁 HTML报告: reports/html/test_report.html")
    print(f"📁 Allure报告: reports/allure-report/index.html")
    
    # 返回适当的退出码
    if passed_count == total_count:
        print("\n🎉 所有测试执行完成！")
        return 0
    else:
        print(f"\n⚠️  有 {total_count - passed_count} 个测试套件失败")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)