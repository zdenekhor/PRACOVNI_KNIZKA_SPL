# Task Time Tracker / Sledování Času na Úkolech

Simple application to track time spent on flight training tasks.
Jednoduchá aplikace na sledování času strávený na letových úkolech.

## Features / Funkce

✓ Add task entries with time spent  
✓ Track multiple entries per task  
✓ View total time and statistics per task  
✓ Count number of task completions  
✓ Export data to CSV  
✓ Data saved automatically  

## Installation / Instalace

No external dependencies needed! Python 3.7+ only.

```bash
python3 task_tracker.py
```

## How to Use / Jak Používat

### 1. Add Task Entry / Přidat Zápis
- Choose option 1
- Enter task number (e.g., **L-13**, L-23, OK-8802)
- Enter time in hours:
  - Format: `1.5` (one and half hours)
  - Or: `1:30` (1 hour 30 minutes)
- Press Enter for today's date or enter custom date (DD.MM.YYYY)

### 2. View Summary / Zobrazit Shrnutí
- Choose option 2
- Shows all tasks with:
  - Number of times completed
  - Total time spent
  - Average time per session

### 3. View Task Details / Detaily Úkolu
- Choose option 3
- Enter task number
- Shows all entries with dates and times

### 4. Delete Entry / Smazat Zápis
- Choose option 4
- Enter task number
- Enter index of entry to delete

### 5. Export to CSV / Exportovat do CSV
- Choose option 5
- Creates `tasks_export.csv` file
- Can be opened in Excel/Calc

## Example / Příklad

```
Task number: L-13
Time: 1.5
Date: (press Enter for 01.05.2024)
✓ Task L-13 added: 1.50 hours on 01.05.2024

Task number: L-13
Time: 0:45
Date: (press Enter for 02.05.2024)
✓ Task L-13 added: 0.75 hours on 02.05.2024

Show Summary:
Task        Count      Total Time      Avg Time
L-13        2          2.25 h          1.13 h
```

## Data Storage / Úložiště Dat

All data is saved in `tasks_data.json` file in the same directory.
Všechna data jsou uložena v souboru `tasks_data.json` v adresáři s aplikací.

Backup this file regularly!
Pravidelně zálohujte tento soubor!
