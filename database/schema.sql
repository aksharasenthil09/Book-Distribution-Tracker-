-- Creates a fresh demo database. Existing tables are never dropped.
CREATE DATABASE IF NOT EXISTS book_distribution_db;
USE book_distribution_db;

CREATE TABLE Students (
    StudentID INT PRIMARY KEY AUTO_INCREMENT,
    AdmissionNumber VARCHAR(20) UNIQUE NOT NULL,
    StudentName VARCHAR(100) NOT NULL,
    Grade INT NOT NULL,
    Section VARCHAR(5),
    RollNumber INT,
    SubjectCombination VARCHAR(30)
);




 	CREATE TABLE Items (
    ItemID INT PRIMARY KEY AUTO_INCREMENT,
    ItemName VARCHAR(120) NOT NULL,
    Grade INT NOT NULL,
    SubjectCombination VARCHAR(30) NOT NULL,
    Category VARCHAR(30) NOT NULL
);


CREATE TABLE Distribution (
    DistributionID INT PRIMARY KEY AUTO_INCREMENT,
    StudentID INT NOT NULL,
    ItemID INT NOT NULL,
    Status VARCHAR(10) NOT NULL,
    DateCollected DATE NULL,
    CollectedBy VARCHAR(15) NULL,
    ReceiverName VARCHAR(100) NULL,
    LastUpdated DATETIME DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CorrectionReason VARCHAR(255) NULL,

    CONSTRAINT fk_distribution_student
        FOREIGN KEY (StudentID)
        REFERENCES Students(StudentID),

    CONSTRAINT fk_distribution_item
        FOREIGN KEY (ItemID)
        REFERENCES Items(ItemID),

    CONSTRAINT uq_student_item
        UNIQUE (StudentID, ItemID)
);


