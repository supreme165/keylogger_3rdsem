#!/usr/bin/env python3
"""
Simple Keylogger Tool - Main Application
"""

import tkinter as tk
from tkinter import messagebox, scrolledtext
import datetime
import threading
import os
import sys

# Import custom modules
from database import Database
from auth import Auth
from logger import KeyLogger

class KeyloggerApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Simple Keylogger Tool")
        self.root.geometry("900x600")
        
        # Initialize components
        self.db = Database()
        self.auth = Auth(self.db)
        self.logger = None
        self.current_user = None
        
        # Colors
        self.bg_color = "#2b2b2b"
        self.fg_color = "#ffffff"
        self.accent = "#007acc"
        
        self.root.configure(bg=self.bg_color)
        self.show_login()
    
    def clear_window(self):
        """Clear all widgets from window"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def show_login(self):
        """Show login screen"""
        self.clear_window()
        
        # Center frame
        frame = tk.Frame(self.root, bg=self.bg_color)
        frame.place(relx=0.5, rely=0.4, anchor='center')
        
        # Title
        tk.Label(frame, text="🔐 Keylogger Tool",
                font=("Arial", 20, "bold"),
                bg=self.bg_color, fg=self.fg_color).pack(pady=20)
        
        tk.Label(frame, text="Educational Purpose Only",
                font=("Arial", 10),
                bg=self.bg_color, fg="#888888").pack(pady=5)
        
        # Username
        tk.Label(frame, text="Username",
                bg=self.bg_color, fg=self.fg_color).pack()
        self.username_entry = tk.Entry(frame, font=("Arial", 11), width=25)
        self.username_entry.pack(pady=5)
        
        # Password
        tk.Label(frame, text="Password",
                bg=self.bg_color, fg=self.fg_color).pack()
        self.password_entry = tk.Entry(frame, show="•", font=("Arial", 11), width=25)
        self.password_entry.pack(pady=5)
        
        # Buttons
        btn_frame = tk.Frame(frame, bg=self.bg_color)
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Login",
                 command=self.login,
                 bg=self.accent, fg="white",
                 width=12, height=1,
                 font=("Arial", 10)).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="Register",
                 command=self.register,
                 bg=self.accent, fg="white",
                 width=12, height=1,
                 font=("Arial", 10)).pack(side="left", padx=5)
        
        # Bind Enter key
        self.root.bind('<Return>', lambda e: self.login())
        self.username_entry.focus()
    
    def login(self):
        """Handle login"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showwarning("Error", "Please enter username and password")
            return
        
        success, result = self.auth.login(username, password)
        if success:
            self.current_user = username
            self.show_dashboard()
        else:
            messagebox.showerror("Error", result)
    
    def register(self):
        """Handle registration"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showwarning("Error", "Please enter username and password")
            return
        
        if len(password) < 4:
            messagebox.showwarning("Error", "Password must be at least 4 characters")
            return
        
        success, result = self.auth.register(username, password)
        if success:
            messagebox.showinfo("Success", result)
            self.username_entry.delete(0, 'end')
            self.password_entry.delete(0, 'end')
        else:
            messagebox.showerror("Error", result)
    
    def show_dashboard(self):
        """Show main dashboard"""
        self.clear_window()
        
        # Top bar
        top_frame = tk.Frame(self.root, bg=self.bg_color, height=50)
        top_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(top_frame, text=f"Welcome, {self.current_user}",
                font=("Arial", 14),
                bg=self.bg_color, fg=self.fg_color).pack(side="left")
        
        tk.Button(top_frame, text="Logout",
                 command=self.show_login,
                 bg="#dc3545", fg="white",
                 font=("Arial", 9)).pack(side="right")
        
        # Main content - Notebook for tabs
        self.notebook = tk.Frame(self.root, bg=self.bg_color)
        self.notebook.pack(expand=True, fill="both", padx=10, pady=5)
        
        # Create tabs
        self.create_logging_tab()
        self.create_history_tab()
    
    def create_logging_tab(self):
        """Create logging tab"""
        tab = tk.Frame(self.notebook, bg=self.bg_color)
        tab.pack(expand=True, fill="both")
        
        # Control buttons
        control_frame = tk.Frame(tab, bg=self.bg_color)
        control_frame.pack(fill="x", pady=10)
        
        self.start_btn = tk.Button(control_frame, text="▶ Start Logging",
                                   command=self.start_logging,
                                   bg="#28a745", fg="white",
                                   width=15, height=2,
                                   font=("Arial", 10))
        self.start_btn.pack(side="left", padx=5)
        
        self.stop_btn = tk.Button(control_frame, text="⏹ Stop Logging",
                                  command=self.stop_logging,
                                  bg="#dc3545", fg="white",
                                  width=15, height=2,
                                  font=("Arial", 10),
                                  state="disabled")
        self.stop_btn.pack(side="left", padx=5)
        
        # Status
        self.status_label = tk.Label(control_frame, text="⚫ Not Logging",
                                     bg=self.bg_color, fg="#888888",
                                     font=("Arial", 10))
        self.status_label.pack(side="left", padx=20)
        
        # Log display
        log_frame = tk.LabelFrame(tab, text="Live Log",
                                  bg=self.bg_color, fg=self.fg_color)
        log_frame.pack(expand=True, fill="both", pady=10)
        
        self.log_display = scrolledtext.ScrolledText(
            log_frame,
            wrap=tk.WORD,
            height=20,
            font=("Courier", 10),
            bg="black",
            fg="#00ff00"
        )
        self.log_display.pack(expand=True, fill="both", padx=5, pady=5)
        
        # Stats
        stats_frame = tk.Frame(tab, bg=self.bg_color)
        stats_frame.pack(fill="x", pady=5)
        
        self.key_count = tk.Label(stats_frame, text="Keys logged: 0",
                                  bg=self.bg_color, fg="#00ff00")
        self.key_count.pack(side="left", padx=10)
    
    def create_history_tab(self):
        """Create history tab"""
        tab = tk.Frame(self.notebook, bg=self.bg_color)
        tab.pack(expand=True, fill="both")
        
        # Refresh button
        btn_frame = tk.Frame(tab, bg=self.bg_color)
        btn_frame.pack(fill="x", pady=10)
        
        tk.Button(btn_frame, text="🔄 Refresh",
                 command=self.load_history,
                 bg=self.accent, fg="white").pack(side="left")
        
        # History display
        self.history_text = scrolledtext.ScrolledText(
            tab,
            wrap=tk.WORD,
            height=20,
            font=("Courier", 10)
        )
        self.history_text.pack(expand=True, fill="both", pady=10)
        
        # Load initial history
        self.load_history()
    
    def on_key_pressed(self, key_str):
        """Callback when key is pressed"""
        def update():
            timestamp = datetime.datetime.now().strftime("%H:%M:%S")
            self.log_display.insert("end", f"[{timestamp}] {key_str}\n")
            self.log_display.see("end")
            if self.logger:
                self.key_count.config(text=f"Keys logged: {self.logger.get_count()}")
        
        self.root.after(0, update)
    
    def start_logging(self):
        """Start keylogging"""
        try:
            self.logger = KeyLogger(self.current_user, self.db, self.on_key_pressed)
            if self.logger.start():
                self.logging_active = True
                self.start_btn.config(state="disabled")
                self.stop_btn.config(state="normal")
                self.status_label.config(text="🟢 Logging Active", fg="#28a745")
                
                self.log_display.insert("end", f"\n{'='*50}\n")
                self.log_display.insert("end", "✅ LOGGING STARTED\n")
                self.log_display.insert("end", f"{'='*50}\n\n")
            else:
                messagebox.showerror("Error", "Failed to start logging")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start: {e}")
    
    def stop_logging(self):
        """Stop keylogging"""
        if self.logger:
            self.logger.stop()
            self.logging_active = False
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            self.status_label.config(text="⚫ Not Logging", fg="#888888")
            
            self.log_display.insert("end", f"\n{'='*50}\n")
            self.log_display.insert("end", "⏹ LOGGING STOPPED\n")
            self.log_display.insert("end", f"{'='*50}\n\n")
    
    def load_history(self):
        """Load log history"""
        self.history_text.delete(1.0, "end")
        logs = self.db.get_logs(self.current_user)
        
        if not logs:
            self.history_text.insert("end", "No logs found\n")
            return
        
        for log in logs:
            self.history_text.insert("end", f"[{log[3]}] {log[2]}\n")
    
    def run(self):
        """Run the application"""
        try:
            self.root.mainloop()
        finally:
            if hasattr(self, 'logger') and self.logger:
                self.logger.stop()
            self.db.close()

# Main entry point
if __name__ == "__main__":
    app = KeyloggerApp()
    app.run()