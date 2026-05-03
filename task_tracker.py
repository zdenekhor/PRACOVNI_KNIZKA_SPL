#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task Time Tracker - Track time spent on flight tasks
Aplikace pro sledování času strávený na letových úkolech
"""

import json
import os
from datetime import datetime
from pathlib import Path

DATA_FILE = "tasks_data.json"

class TaskTracker:
    def __init__(self):
        self.tasks = self.load_data()
    
    def load_data(self):
        """Load tasks from JSON file"""
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def save_data(self):
        """Save tasks to JSON file"""
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.tasks, f, indent=2, ensure_ascii=False)
    
    def add_task(self, task_number, time_hours, date=None):
        """Add a new task entry"""
        if date is None:
            date = datetime.now().strftime("%d.%m.%Y")
        
        if task_number not in self.tasks:
            self.tasks[task_number] = {
                "entries": [],
                "total_time": 0,
                "count": 0
            }
        
        # Convert time to float (handle both "1:30" and "1.5" formats)
        if isinstance(time_hours, str):
            if ':' in time_hours:
                parts = time_hours.split(':')
                time_float = float(parts[0]) + float(parts[1]) / 60
            else:
                time_float = float(time_hours)
        else:
            time_float = float(time_hours)
        
        self.tasks[task_number]["entries"].append({
            "date": date,
            "time": time_float
        })
        self.tasks[task_number]["total_time"] += time_float
        self.tasks[task_number]["count"] += 1
        
        self.save_data()
        print(f"✓ Task {task_number} added: {time_float:.2f} hours on {date}")
    
    def show_summary(self):
        """Display summary of all tasks"""
        if not self.tasks:
            print("No tasks recorded yet.")
            return
        
        print("\n" + "="*70)
        print("TASK TIME SUMMARY / SHRNUTÍ ÚKOLŮ")
        print("="*70)
        print(f"{'Task':<15} {'Count':<10} {'Total Time':<15} {'Avg Time':<15}")
        print("-"*70)
        
        total_all = 0
        count_all = 0
        
        for task_num in sorted(self.tasks.keys()):
            task = self.tasks[task_num]
            count = task["count"]
            total = task["total_time"]
            avg = total / count if count > 0 else 0
            
            print(f"{task_num:<15} {count:<10} {total:.2f} h{'':<9} {avg:.2f} h")
            total_all += total
            count_all += count
        
        print("-"*70)
        print(f"{'TOTAL':<15} {count_all:<10} {total_all:.2f} h")
        print("="*70 + "\n")
    
    def show_task_details(self, task_number):
        """Show details for specific task"""
        if task_number not in self.tasks:
            print(f"Task {task_number} not found.")
            return
        
        task = self.tasks[task_number]
        print(f"\n{'='*50}")
        print(f"TASK: {task_number}")
        print(f"{'='*50}")
        print(f"{'Date':<15} {'Time (hours)':<15}")
        print(f"{'-'*50}")
        
        for entry in task["entries"]:
            print(f"{entry['date']:<15} {entry['time']:.2f}")
        
        print(f"{'-'*50}")
        print(f"Total entries: {task['count']}")
        print(f"Total time: {task['total_time']:.2f} hours")
        avg = task['total_time'] / task['count']
        print(f"Average time: {avg:.2f} hours")
        print(f"{'='*50}\n")
    
    def delete_entry(self, task_number, entry_index):
        """Delete a specific entry"""
        if task_number not in self.tasks:
            print(f"Task {task_number} not found.")
            return
        
        if entry_index < 0 or entry_index >= len(self.tasks[task_number]["entries"]):
            print("Invalid entry index.")
            return
        
        removed = self.tasks[task_number]["entries"].pop(entry_index)
        self.tasks[task_number]["total_time"] -= removed["time"]
        self.tasks[task_number]["count"] -= 1
        
        if self.tasks[task_number]["count"] == 0:
            del self.tasks[task_number]
        
        self.save_data()
        print(f"✓ Entry deleted: {removed['date']} ({removed['time']:.2f} h)")
    
    def export_csv(self):
        """Export data to CSV file"""
        csv_file = "tasks_export.csv"
        with open(csv_file, 'w', encoding='utf-8') as f:
            f.write("Task,Date,Time (hours)\n")
            for task_num in sorted(self.tasks.keys()):
                for entry in self.tasks[task_num]["entries"]:
                    f.write(f"{task_num},{entry['date']},{entry['time']:.2f}\n")
        print(f"✓ Data exported to {csv_file}")

def print_menu():
    print("\n" + "="*50)
    print("TASK TIME TRACKER / SLEDOVÁNÍ ČASU NA ÚKOLECH")
    print("="*50)
    print("1. Add new task entry / Přidat nový zápis")
    print("2. Show summary / Zobrazit shrnutí")
    print("3. Show task details / Detaily úkolu")
    print("4. Delete entry / Smazat zápis")
    print("5. Export to CSV / Exportovat do CSV")
    print("6. Exit / Ukončit")
    print("="*50)

def main():
    tracker = TaskTracker()
    
    while True:
        print_menu()
        choice = input("Choose option / Zvolte možnost (1-6): ").strip()
        
        if choice == "1":
            task_num = input("Task number (e.g., L-13) / Číslo úkolu: ").strip().upper()
            time_input = input("Time in hours (e.g., 1.5 or 1:30) / Čas v hodinách: ").strip()
            date = input("Date (DD.MM.YYYY) or press Enter for today / Datum: ").strip()
            
            try:
                tracker.add_task(task_num, time_input, date if date else None)
            except ValueError:
                print("Invalid time format. Use 1.5 or 1:30")
        
        elif choice == "2":
            tracker.show_summary()
        
        elif choice == "3":
            task_num = input("Task number / Číslo úkolu: ").strip().upper()
            tracker.show_task_details(task_num)
        
        elif choice == "4":
            task_num = input("Task number / Číslo úkolu: ").strip().upper()
            tracker.show_task_details(task_num)
            try:
                entry_idx = int(input("Entry index to delete / Index k smazání: "))
                tracker.delete_entry(task_num, entry_idx)
            except ValueError:
                print("Invalid index.")
        
        elif choice == "5":
            tracker.export_csv()
        
        elif choice == "6":
            print("Goodbye! / Nashledanou!")
            break
        
        else:
            print("Invalid option / Neplatná možnost")

if __name__ == "__main__":
    main()
