-- Entirely fictional demonstration records. Run once after schema.sql.
USE book_distribution_db;
START TRANSACTION;
INSERT INTO Students (AdmissionNumber, StudentName, Grade, Section, RollNumber, SubjectCombination) VALUES
('DEMO-001', 'Demo Student One', 11, 'A', 1, 'PCM'),
('DEMO-002', 'Demo Student Two', 11, 'A', 2, 'PCB'),
('DEMO-003', 'Demo Student Three', 12, 'B', 3, 'Commerce');
INSERT INTO Items (ItemName, Grade, SubjectCombination, Category) VALUES
('Physics Textbook', 11, 'PCM', 'Textbook'),
('Chemistry Textbook', 11, 'ALL', 'Textbook'),
('Biology Textbook', 11, 'PCB', 'Textbook'),
('Accountancy Textbook', 12, 'Commerce', 'Textbook');
INSERT INTO Distribution (StudentID, ItemID, Status, DateCollected, CollectedBy, ReceiverName)
SELECT s.StudentID, i.ItemID,
CASE WHEN s.AdmissionNumber = 'DEMO-001' THEN 'Collected' ELSE 'Pending' END,
CASE WHEN s.AdmissionNumber = 'DEMO-001' THEN '2026-01-15' ELSE NULL END,
CASE WHEN s.AdmissionNumber = 'DEMO-001' THEN 'Student' ELSE NULL END,
CASE WHEN s.AdmissionNumber = 'DEMO-001' THEN 'Demo Student One' ELSE NULL END
FROM Students s JOIN Items i ON s.Grade = i.Grade
AND (s.SubjectCombination = i.SubjectCombination OR i.SubjectCombination = 'ALL')
WHERE s.AdmissionNumber IN ('DEMO-001', 'DEMO-002', 'DEMO-003');
COMMIT;
