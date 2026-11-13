# 📚 Book Distribution Tracker

**A desktop application for organising school book distribution, recording student collections, and analysing pending items.**

**Python · Tkinter · MySQL · NumPy · Matplotlib · Optional Google Gemini**  
*CBSE Class XII Informatics Practices (065) | Academic Year 2026–27*

> **School implementation status:** Developed as an educational project, the Book Distribution Tracker is **currently being prepared for implementation at my school**. 

![Book Distribution Tracker main dashboard](screenshots/dashboard.png)

## Why I built it

At my school, students sometimes misplace their book lists or find it difficult to keep track of which textbooks and educational materials they have collected. For school staff, distributing books across Grades 9–12 involves maintaining accurate student-wise records, identifying pending collections, and ensuring that students receive the appropriate materials.

I developed the **Digital Book Distribution Tracker** to address this practical problem. The application brings student management, item records, individual and bulk distribution, collection histories, and pending collections into a single interface backed by a relational database.

My goal was to reduce confusion caused by misplaced book lists, simplify administrative work, and make school book distribution more organised, accurate, and efficient.

## What it does

| Module | Function |
|---|---|
| **Student Management** | Add, search, edit, and maintain student records |
| **Item Management** | Manage books and other distributable items by grade and subject combination |
| **Student Distribution** | Review and update items for an individual student |
| **Bulk Distribution** | Record distribution of an item to eligible students in a group |
| **Pending Collections** | View items still awaiting collection |
| **Search Student and Collection History** | Find a student and inspect item-level collection records |
| **Reports and Charts** | View totals, collection rates, and grade/category charts |
| **AI Distribution Insights (optional)** | Generate written observations from aggregate statistics using Gemini |

## See the application

### 1. Student and item records

Manage student details and the books or materials available for distribution.

![Student Management screen](screenshots/student_management.png)

![Item Management screen](screenshots/item_management.png)

### 2. Individual and bulk distribution

Record collections for one student or select eligible students for a group distribution.

![Student Distribution screen](screenshots/student_distribution.png)

![Bulk Distribution screen](screenshots/bulk_distribution.png)

### 3. Pending collections and student history

Identify uncollected items and review the collection history associated with a student.

![Pending Collections screen](screenshots/pending_collections.png)

![Student Search and Collection History screen](screenshots/search_history.png)

### 4. Reports and visual analysis

Summarise collected and pending records, then compare grade-wise results using charts.

![Reports and Charts screen](screenshots/reports.png)

![Grade-wise distribution chart](screenshots/grade_chart.png)

![Collected versus pending chart](screenshots/collection_chart.png)

### 5. Optional AI insights

Gemini can turn aggregate collection statistics into concise written observations. The core distribution workflows do not require AI.

![AI Distribution Insights screen](screenshots/ai_insights.png)

*Screenshots use fictional demonstration data, not real student records.*

##  Technical architecture

| Layer | Technology | Role |
|---|---|---|
| Desktop UI | Python / Tkinter | Navigation, forms, and collection workflows |
| Application logic | Python modules | Student, item, distribution, and reporting functions |
| Database | MySQL | Persistent relational records |
| Connector | `mysql-connector-python` | Python-to-MySQL access |
| Analysis and charts | NumPy / Matplotlib | Statistics and visual reporting |
| Optional AI | Google Gemini API | Narrative summaries of aggregate results |

### Relational model

```text
Students (1) ─────< Distribution >───── (1) Items
                   (many records)
```

- **Students:** admission number, name, grade, section, roll number, and subject combination.
- **Items:** item name, grade, subject combination, and category.
- **Distribution:** links a student to an item and stores collection status and related details.

Foreign keys enforce references to existing students and items. A **unique `(StudentID, ItemID)` constraint** helps prevent duplicate records for the same student–item pair. Grade and subject-combination eligibility is handled in application logic.

##  Engineering decisions

**Database-level integrity.** A relational schema with foreign keys and a unique student–item constraint supports consistent distribution records.

**Eligibility-aware workflows.** Grade and subject-combination fields help determine which materials apply to which students.

**Modular design.** Separate Python modules organise student management, item management, distribution, searching, and reporting.

**Privacy-conscious demonstration.** The public project uses fictional sample data and a local environment configuration; actual passwords and API keys should never be committed.

##  Run locally

**Requirements:** Windows, Python, MySQL Server, and the packages listed in `requirements.txt`.

1. Clone or download this repository.
2. Install Python packages:

   ```bash
   pip install -r requirements.txt
   ```

3. Import `database/schema.sql` into a local MySQL instance; optionally import `database/sample_data.sql` for fictional demonstration records.
4. Copy `.env.example` to `.env` and enter your **local** MySQL settings. Configure a Gemini API key only if using optional AI insights.
5. Launch:

   ```bash
   python main.py
   ```

**Note:** MySQL Server is a separate prerequisite; a packaged Windows executable does not necessarily install or configure MySQL. Check the full User Guide for operational instructions.

## Testing and Validation

The Book Distribution Tracker was tested to verify its functionality, reliability, and database connectivity.

### Features Tested

- Student Management – Add, update, search, and delete student records.
- Item Management – Add, update, search, and delete book and item records.
- Individual Distribution – Record and update items collected by students.
- Bulk Distribution – Distribute items to multiple students.
- Search Student – Retrieve student details and collection records.
- Pending Collections – Identify students with outstanding items.
- Reports – Generate distribution summaries and statistics.
- MySQL Connectivity – Verify database connections, queries, and data retrieval.
- Application Navigation – Verify that all modules and buttons function correctly.
- Windows Executable – Verify that the packaged `.exe` launches and operates correctly.

### Testing Environment

- Operating System: Windows 10
- Programming Language: Python
- Database: MySQL Server 8.0
- Interface: Tkinter
- Deployment: Standalone Windows executable (.exe)

The application was also tested on a separate Windows 10 computer with MySQL Server installed.

### Testing Outcome

All major features were tested and confirmed to be functioning correctly. Student records, item management, distribution operations, pending collections, and reports were verified.

The packaged Windows executable was also tested successfully.

**Final Status: Testing completed successfully. All major modules are working as expected in the configured environment.**


## Documentation

- [User Guide (PDF)](USER%20GUIDE.pdf) — module walkthroughs and screenshots.
- [Technical Documentation (PDF)](TECHNICAL%20DOCUMENTATION.pdf) — source structure, schema, architecture, and implementation details.



**Developed by Akshara Senthil**  
*CBSE Class XII · Informatics Practices (065) · 2026–27*
