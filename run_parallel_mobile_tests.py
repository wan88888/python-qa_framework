#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
并行执行Android和iOS移动测试脚本
"""

import subprocess
import threading
import time
import os

def run_android_test():
    """运行Android测试"""
    print("🤖 开始运行Android测试...")
    start_time = time.time()
    
    # 激活虚拟环境并运行Android测试
    cmd = [
        "bash", "-c", 
        "source venv/bin/activate && pytest tests/mobile/test_mobile_login.py::TestMobileLogin::test_android_login --mobile --platform=android -v -s"
    ]
    
    try:
        result = subprocess.run(
            cmd,
            cwd="/Users/wan/Trae/python-qa_framework",
            capture_output=True,
            text=True,
            timeout=300  # 5分钟超时
        )
        
        duration = time.time() - start_time
        
        print(f"\n=== Android测试结果 ({duration:.2f}s) ===")
        if result.returncode == 0:
            print("✅ Android测试通过")
            # 提取关键信息
            if "登录测试通过" in result.stdout:
                print("🎉 Android登录功能验证成功")
        else:
            print("❌ Android测试失败")
            if result.stderr:
                print("错误信息:")
                print(result.stderr)
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("❌ Android测试超时")
        return False
    except Exception as e:
        print(f"❌ Android测试执行异常: {e}")
        return False

def run_ios_test():
    """运行iOS测试"""
    print("📱 开始运行iOS测试...")
    start_time = time.time()
    
    # 激活虚拟环境并运行iOS测试
    cmd = [
        "bash", "-c", 
        "source venv/bin/activate && pytest tests/mobile/test_mobile_login.py::TestMobileLogin::test_ios_login --mobile --platform=ios -v -s"
    ]
    
    try:
        result = subprocess.run(
            cmd,
            cwd="/Users/wan/Trae/python-qa_framework",
            capture_output=True,
            text=True,
            timeout=300  # 5分钟超时
        )
        
        duration = time.time() - start_time
        
        print(f"\n=== iOS测试结果 ({duration:.2f}s) ===")
        if result.returncode == 0:
            print("✅ iOS测试通过")
            # 提取关键信息
            if "登录测试通过" in result.stdout:
                print("🎉 iOS登录功能验证成功")
        else:
            print("❌ iOS测试失败")
            if result.stderr:
                print("错误信息:")
                print(result.stderr)
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("❌ iOS测试超时")
        return False
    except Exception as e:
        print(f"❌ iOS测试执行异常: {e}")
        return False

def main():
    """主函数 - 并行执行Android和iOS测试"""
    print("🚀 开始并行执行Android和iOS移动测试")
    print("确保Appium服务器已启动:")
    print("  - Android: http://localhost:4723")
    print("  - iOS: http://localhost:4724")
    print("-" * 50)
    
    start_time = time.time()
    
    # 用于存储测试结果
    results = {"android": False, "ios": False}
    
    def android_wrapper():
        results["android"] = run_android_test()
    
    def ios_wrapper():
        results["ios"] = run_ios_test()
    
    # 创建线程
    android_thread = threading.Thread(target=android_wrapper, name="AndroidTest")
    ios_thread = threading.Thread(target=ios_wrapper, name="iOSTest")
    
    # 启动线程
    android_thread.start()
    time.sleep(2)  # iOS测试延迟2秒启动，避免资源冲突
    ios_thread.start()
    
    # 等待两个线程完成
    android_thread.join()
    ios_thread.join()
    
    end_time = time.time()
    total_time = end_time - start_time
    
    # 统计结果
    passed_count = sum(results.values())
    failed_count = len(results) - passed_count
    
    print("\n" + "=" * 60)
    print("📊 并行测试执行完成")
    print("=" * 60)
    print(f"🤖 Android: {'✅ 通过' if results['android'] else '❌ 失败'}")
    print(f"📱 iOS: {'✅ 通过' if results['ios'] else '❌ 失败'}")
    print(f"\n📈 总计: {passed_count} 通过, {failed_count} 失败")
    print(f"⏱️  总耗时: {total_time:.2f}秒")
    print("=" * 60)
    
    # 返回适当的退出码
    return 0 if failed_count == 0 else 1

if __name__ == "__main__":
    import sys
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n⚠️  测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 执行异常: {str(e)}")
        sys.exit(1)