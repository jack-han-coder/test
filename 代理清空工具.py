# -*- coding: utf-8 -*-
import os
import sys
import subprocess
import ctypes
import tkinter as tk
from tkinter import messagebox, ttk
import re

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    if not is_admin():
        try:
            ctypes.windll.shell32.ShellExecuteW(
                None, "runas", sys.executable, " ".join(sys.argv), None, 1
            )
        except Exception as e:
            messagebox.showerror("错误", f"无法以管理员权限运行: {e}")
        sys.exit()

class ProxyCleaner:
    def __init__(self, root):
        self.root = root
        self.root.title("代理清空工具 v1.0")
        self.root.geometry("500x400")
        self.root.resizable(False, False)
        
        self.setup_ui()
        
    def setup_ui(self):
        # 标题
        title_frame = tk.Frame(self.root, bg="#E74C3C", height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="代理清空工具", 
                              font=("微软雅黑", 16, "bold"), bg="#E74C3C", fg="white")
        title_label.pack(expand=True)
        
        # 主内容区
        content = tk.Frame(self.root, padx=20, pady=20)
        content.pack(fill=tk.BOTH, expand=True)
        
        # 当前代理状态
        status_frame = tk.LabelFrame(content, text="当前代理状态", font=("微软雅黑", 10))
        status_frame.pack(fill=tk.X, pady=10)
        
        self.status_label = tk.Label(status_frame, text="点击下方按钮查询", 
                                     font=("微软雅黑", 10), fg="gray")
        self.status_label.pack(pady=10)
        
        # 按钮区
        btn_frame = tk.Frame(content)
        btn_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(btn_frame, text="🔍 查询当前代理", 
                  command=self.query_proxy, width=25).pack(pady=5)
        ttk.Button(btn_frame, text="🧹 清空系统代理", 
                  command=self.clear_system_proxy, width=25).pack(pady=5)
        ttk.Button(btn_frame, text="🌐 清空IE/Edge代理", 
                  command=self.clear_ie_proxy, width=25).pack(pady=5)
        ttk.Button(btn_frame, text="📡 设置所有网卡为DHCP自动获取", 
                  command=self.set_dhcp_all, width=25).pack(pady=5)
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = tk.Label(self.root, textvariable=self.status_var, 
                             bd=1, relief=tk.SUNKEN, anchor=tk.W,
                             font=("微软雅黑", 9))
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def run_reg_query(self, key, value):
        try:
            result = subprocess.run(
                f'reg query "{key}" /v {value}',
                capture_output=True, text=True, encoding='utf-8', errors='ignore', shell=True
            )
            return result.stdout
        except:
            return ""
    
    def run_reg_delete(self, key, value):
        try:
            result = subprocess.run(
                f'reg delete "{key}" /v {value} /f',
                capture_output=True, text=True, encoding='utf-8', errors='ignore', shell=True
            )
            return result.returncode == 0
        except:
            return False
    
    def run_reg_add(self, key, value, data, reg_type="REG_SZ"):
        try:
            result = subprocess.run(
                f'reg add "{key}" /v {value} /t {reg_type} /d "{data}" /f',
                capture_output=True, text=True, encoding='utf-8', errors='ignore', shell=True
            )
            return result.returncode == 0
        except:
            return False
    
    def get_adapters(self):
        try:
            result = subprocess.run(
                'netsh interface show interface',
                capture_output=True, text=True, encoding='gbk', errors='ignore', shell=True
            )
            
            adapters = []
            lines = result.stdout.strip().split('\n')
            
            for line in lines:
                line = line.strip()
                # 跳过标题行和空行
                if not line or '---' in line or '管理员状态' in line or 'Admin' in line:
                    continue
                
                # 检查是否已启用
                if '已启用' in line or 'Enabled' in line:
                    # 提取接口名称（最后一个字段）
                    # 格式: 已启用  已连接  专用  以太网
                    parts = line.split()
                    if len(parts) >= 4:
                        # 接口名称是最后一个部分
                        name = parts[-1]
                        if name and name not in ['Loopback']:
                            adapters.append(name)
            
            return adapters
        except Exception as e:
            print(f"Error: {e}")
            return []
    
    def query_proxy(self):
        self.status_var.set("正在查询代理状态...")
        self.root.update()
        
        result = []
        
        # 系统代理
        sys_proxy = self.run_reg_query(
            "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings", 
            "ProxyServer"
        )
        if "ProxyServer" in sys_proxy and "REG_SZ" in sys_proxy:
            result.append("系统代理: 已设置")
            for line in sys_proxy.split('\n'):
                if 'REG_SZ' in line:
                    result.append(f"  {line.strip()}")
        else:
            result.append("系统代理: 未设置")
        
        # 代理启用状态
        enable = self.run_reg_query(
            "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings", 
            "ProxyEnable"
        )
        if "ProxyEnable" in enable and "REG_DWORD" in enable:
            for line in enable.split('\n'):
                if 'REG_DWORD' in line:
                    val = line.strip().split()[-1] if line.strip() else ""
                    if val == "0x1":
                        result.append("代理状态: 已启用")
                    else:
                        result.append("代理状态: 已禁用")
        
        # 自动配置脚本
        auto_config = self.run_reg_query(
            "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings", 
            "AutoConfigURL"
        )
        if "AutoConfigURL" in auto_config and "REG_SZ" in auto_config:
            result.append("自动配置脚本: 已设置")
        else:
            result.append("自动配置脚本: 未设置")
        
        # 环境变量代理
        http_proxy = os.environ.get('HTTP_PROXY', os.environ.get('http_proxy', ''))
        https_proxy = os.environ.get('HTTPS_PROXY', os.environ.get('https_proxy', ''))
        
        if http_proxy or https_proxy:
            result.append("环境变量代理: 已设置")
            if http_proxy:
                result.append(f"  HTTP_PROXY: {http_proxy}")
            if https_proxy:
                result.append(f"  HTTPS_PROXY: {https_proxy}")
        else:
            result.append("环境变量代理: 未设置")
        
        self.status_label.config(text="\n".join(result), fg="black", justify=tk.LEFT)
        self.status_var.set("查询完成")
    
    def clear_system_proxy(self):
        self.status_var.set("正在清空系统代理...")
        self.root.update()
        
        key = "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings"
        
        # 禁用代理
        self.run_reg_add(key, "ProxyEnable", "0", "REG_DWORD")
        # 清空代理服务器
        self.run_reg_delete(key, "ProxyServer")
        # 清空自动配置脚本
        self.run_reg_delete(key, "AutoConfigURL")
        # 清空代理覆盖列表
        self.run_reg_delete(key, "ProxyOverride")
        
        # 刷新系统设置
        self.refresh_internet_settings()
        
        self.status_var.set("系统代理已清空")
        messagebox.showinfo("完成", "系统代理已清空！")
    
    def clear_ie_proxy(self):
        self.status_var.set("正在清空IE/Edge代理...")
        self.root.update()
        
        key = "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings"
        
        # 清空所有代理相关设置
        self.run_reg_add(key, "ProxyEnable", "0", "REG_DWORD")
        self.run_reg_delete(key, "ProxyServer")
        self.run_reg_delete(key, "AutoConfigURL")
        self.run_reg_delete(key, "ProxyOverride")
        
        # 清空连接设置
        conn_key = "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings\\Connections"
        self.run_reg_delete(conn_key, "DefaultConnectionSettings")
        self.run_reg_delete(conn_key, "SavedLegacySettings")
        
        self.refresh_internet_settings()
        
        self.status_var.set("IE/Edge代理已清空")
        messagebox.showinfo("完成", "IE/Edge代理已清空！")
    
    def set_dhcp_all(self):
        if not messagebox.askyesno("确认", "确定要将所有网卡设置为DHCP自动获取IP吗？"):
            return
        
        self.status_var.set("正在设置所有网卡为DHCP...")
        self.root.update()
        
        adapters = self.get_adapters()
        if not adapters:
            self.status_var.set("未检测到网卡")
            messagebox.showwarning("警告", "未检测到已启用的网卡！")
            return
        
        success = []
        failed = []
        
        for adapter in adapters:
            try:
                # 设置IP为DHCP
                r1 = subprocess.run(
                    f'netsh interface ip set address name="{adapter}" source=dhcp',
                    capture_output=True, shell=True
                )
                # 设置DNS为DHCP
                r2 = subprocess.run(
                    f'netsh interface ip set dns name="{adapter}" source=dhcp',
                    capture_output=True, shell=True
                )
                
                if r1.returncode == 0 and r2.returncode == 0:
                    success.append(adapter)
                else:
                    failed.append(adapter)
            except:
                failed.append(adapter)
        
        msg = []
        if success:
            msg.append(f"✓ 成功设置:\n  " + "\n  ".join(success))
        if failed:
            msg.append(f"✗ 设置失败:\n  " + "\n  ".join(failed))
        
        self.status_var.set(f"已处理 {len(success)} 个网卡")
        messagebox.showinfo("完成", "\n\n".join(msg))
    
    def refresh_internet_settings(self):
        try:
            # 通知系统设置已更改
            ctypes.windll.wininet.InternetSetOptionW(0, 39, 0, 0)  # INTERNET_OPTION_SETTINGS_CHANGED
            ctypes.windll.wininet.InternetSetOptionW(0, 37, 0, 0)  # INTERNET_OPTION_REFRESH
        except:
            pass

def main():
    if not is_admin():
        run_as_admin()
        return
    
    root = tk.Tk()
    app = ProxyCleaner(root)
    root.mainloop()

if __name__ == "__main__":
    main()