USE [UNIVERSITY MANAGEMENT SYSTEM];
GO

-- ==========================================================
-- STEP 1: CREATE DEDICATED SCHEMA [Project3]
-- ==========================================================
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'Project3')
BEGIN
    EXEC('CREATE SCHEMA [Project3]');
END
GO

-- ==========================================================
-- STEP 2: CREATE ALL 28 NORMALIZED (3NF) TABLES
-- ==========================================================

IF OBJECT_ID('[Project3].[PERSON]', 'U') IS NULL
CREATE TABLE [Project3].[PERSON] (
    PersonID INT IDENTITY(1,1) PRIMARY KEY,
    CNIC NVARCHAR(15) UNIQUE CHECK (CNIC LIKE '[0-9][0-9][0-9][0-9][0-9]-[0-9][0-9][0-9][0-9][0-9][0-9][0-9]-[0-9]'),
    FirstName NVARCHAR(60) NOT NULL,
    LastName NVARCHAR(60) NOT NULL,
    Gender NVARCHAR(15) CHECK (Gender IN ('Male', 'Female', 'Other')),
    DateOfBirth DATE,
    Email NVARCHAR(150) UNIQUE,
    Phone NVARCHAR(25),
    Address NVARCHAR(255),
    PersonType NVARCHAR(30) NOT NULL CHECK (PersonType IN ('Student', 'Faculty', 'Staff'))
);

IF OBJECT_ID('[Project3].[DEPARTMENT]', 'U') IS NULL
CREATE TABLE [Project3].[DEPARTMENT] (
    DeptID INT IDENTITY(1,1) PRIMARY KEY,
    DeptCode NVARCHAR(20) NOT NULL UNIQUE,
    DeptName NVARCHAR(120) NOT NULL UNIQUE,
    Building NVARCHAR(80)
);

IF OBJECT_ID('[Project3].[PROGRAM]', 'U') IS NULL
CREATE TABLE [Project3].[PROGRAM] (
    ProgramID INT IDENTITY(1,1) PRIMARY KEY,
    DeptID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[DEPARTMENT](DeptID),
    ProgramCode NVARCHAR(20) NOT NULL UNIQUE,
    ProgramName NVARCHAR(120) NOT NULL,
    DegreeLevel NVARCHAR(30) NOT NULL,
    TotalCreditHours INT NOT NULL CHECK (TotalCreditHours > 0)
);

IF OBJECT_ID('[Project3].[STUDENT]', 'U') IS NULL
CREATE TABLE [Project3].[STUDENT] (
    StudentID INT IDENTITY(1,1) PRIMARY KEY,
    PersonID INT NOT NULL UNIQUE FOREIGN KEY REFERENCES [Project3].[PERSON](PersonID),
    ProgramID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[PROGRAM](ProgramID),
    RegistrationNo NVARCHAR(50) NOT NULL UNIQUE,
    BatchYear INT NOT NULL,
    AdmissionDate DATE NOT NULL,
    AcademicStatus NVARCHAR(30) NOT NULL DEFAULT 'Active' CHECK (AcademicStatus IN ('Active', 'Probation', 'Graduated', 'Suspended'))
);

IF OBJECT_ID('[Project3].[FACULTY]', 'U') IS NULL
CREATE TABLE [Project3].[FACULTY] (
    FacultyID INT IDENTITY(1,1) PRIMARY KEY,
    PersonID INT NOT NULL UNIQUE FOREIGN KEY REFERENCES [Project3].[PERSON](PersonID),
    DeptID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[DEPARTMENT](DeptID),
    EmployeeNo NVARCHAR(50) NOT NULL UNIQUE,
    Designation NVARCHAR(80) NOT NULL,
    HireDate DATE NOT NULL
);

IF OBJECT_ID('[Project3].[ADMIN_STAFF]', 'U') IS NULL
CREATE TABLE [Project3].[ADMIN_STAFF] (
    StaffID INT IDENTITY(1,1) PRIMARY KEY,
    PersonID INT NOT NULL UNIQUE FOREIGN KEY REFERENCES [Project3].[PERSON](PersonID),
    DeptID INT NULL FOREIGN KEY REFERENCES [Project3].[DEPARTMENT](DeptID),
    RoleTitle NVARCHAR(80) NOT NULL,
    HireDate DATE NOT NULL
);

IF OBJECT_ID('[Project3].[SEMESTER]', 'U') IS NULL
CREATE TABLE [Project3].[SEMESTER] (
    SemesterID INT IDENTITY(1,1) PRIMARY KEY,
    SemesterName NVARCHAR(50) NOT NULL UNIQUE,
    StartDate DATE NOT NULL,
    EndDate DATE NOT NULL,
    IsCurrent BIT NOT NULL DEFAULT 0
);

IF OBJECT_ID('[Project3].[COURSE]', 'U') IS NULL
CREATE TABLE [Project3].[COURSE] (
    CourseID INT IDENTITY(1,1) PRIMARY KEY,
    DeptID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[DEPARTMENT](DeptID),
    CourseCode NVARCHAR(25) NOT NULL UNIQUE,
    CourseTitle NVARCHAR(150) NOT NULL,
    CreditHours TINYINT NOT NULL CHECK (CreditHours BETWEEN 1 AND 6)
);

IF OBJECT_ID('[Project3].[COURSE_PREREQUISITE]', 'U') IS NULL
CREATE TABLE [Project3].[COURSE_PREREQUISITE] (
    CourseID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[COURSE](CourseID),
    PrereqCourseID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[COURSE](CourseID),
    PRIMARY KEY (CourseID, PrereqCourseID),
    CHECK (CourseID <> PrereqCourseID)
);

IF OBJECT_ID('[Project3].[CLASSROOM]', 'U') IS NULL
CREATE TABLE [Project3].[CLASSROOM] (
    RoomID INT IDENTITY(1,1) PRIMARY KEY,
    RoomCode NVARCHAR(30) NOT NULL UNIQUE,
    Building NVARCHAR(80) NOT NULL,
    Capacity INT NOT NULL CHECK (Capacity > 0),
    RoomType NVARCHAR(30) NOT NULL DEFAULT 'Lecture Hall'
);

IF OBJECT_ID('[Project3].[COURSE_OFFERING]', 'U') IS NULL
CREATE TABLE [Project3].[COURSE_OFFERING] (
    OfferingID INT IDENTITY(1,1) PRIMARY KEY,
    CourseID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[COURSE](CourseID),
    SemesterID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[SEMESTER](SemesterID),
    FacultyID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[FACULTY](FacultyID),
    RoomID INT NULL FOREIGN KEY REFERENCES [Project3].[CLASSROOM](RoomID),
    SectionName NVARCHAR(20) NOT NULL,
    MaxSeats INT NOT NULL DEFAULT 50 CHECK (MaxSeats > 0)
);

IF OBJECT_ID('[Project3].[CLASS_SCHEDULE]', 'U') IS NULL
CREATE TABLE [Project3].[CLASS_SCHEDULE] (
    ScheduleID INT IDENTITY(1,1) PRIMARY KEY,
    OfferingID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[COURSE_OFFERING](OfferingID),
    DayOfWeek NVARCHAR(15) NOT NULL,
    StartTime TIME NOT NULL,
    EndTime TIME NOT NULL
);

IF OBJECT_ID('[Project3].[ENROLLMENT]', 'U') IS NULL
CREATE TABLE [Project3].[ENROLLMENT] (
    EnrollmentID INT IDENTITY(1,1) PRIMARY KEY,
    StudentID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[STUDENT](StudentID),
    OfferingID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[COURSE_OFFERING](OfferingID),
    EnrollmentDate DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    Status NVARCHAR(25) NOT NULL DEFAULT 'Enrolled',
    CONSTRAINT UQ_Project3_ENROLLMENT UNIQUE (StudentID, OfferingID)
);

IF OBJECT_ID('[Project3].[ATTENDANCE]', 'U') IS NULL
CREATE TABLE [Project3].[ATTENDANCE] (
    AttendanceID INT IDENTITY(1,1) PRIMARY KEY,
    EnrollmentID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[ENROLLMENT](EnrollmentID),
    ClassDate DATE NOT NULL,
    Status NVARCHAR(15) NOT NULL CHECK (Status IN ('Present', 'Absent', 'Late', 'Leave')),
    CONSTRAINT UQ_Project3_ATTENDANCE UNIQUE (EnrollmentID, ClassDate)
);

IF OBJECT_ID('[Project3].[ASSESSMENT]', 'U') IS NULL
CREATE TABLE [Project3].[ASSESSMENT] (
    AssessmentID INT IDENTITY(1,1) PRIMARY KEY,
    OfferingID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[COURSE_OFFERING](OfferingID),
    Title NVARCHAR(100) NOT NULL,
    AssessmentType NVARCHAR(30) NOT NULL,
    TotalMarks DECIMAL(6,2) NOT NULL CHECK (TotalMarks > 0),
    Weightage DECIMAL(5,2) NOT NULL CHECK (Weightage BETWEEN 0 AND 100),
    DueDate DATE NULL
);

IF OBJECT_ID('[Project3].[ASSESSMENT_RESULT]', 'U') IS NULL
CREATE TABLE [Project3].[ASSESSMENT_RESULT] (
    ResultID INT IDENTITY(1,1) PRIMARY KEY,
    AssessmentID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[ASSESSMENT](AssessmentID),
    EnrollmentID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[ENROLLMENT](EnrollmentID),
    ObtainedMarks DECIMAL(6,2) NOT NULL CHECK (ObtainedMarks >= 0),
    CONSTRAINT UQ_Project3_RESULT UNIQUE (AssessmentID, EnrollmentID)
);

IF OBJECT_ID('[Project3].[FINAL_GRADE]', 'U') IS NULL
CREATE TABLE [Project3].[FINAL_GRADE] (
    GradeID INT IDENTITY(1,1) PRIMARY KEY,
    EnrollmentID INT NOT NULL UNIQUE FOREIGN KEY REFERENCES [Project3].[ENROLLMENT](EnrollmentID),
    TotalPercentage DECIMAL(5,2) NOT NULL CHECK (TotalPercentage BETWEEN 0 AND 100),
    LetterGrade NVARCHAR(5) NOT NULL,
    GradePoints DECIMAL(3,2) NOT NULL CHECK (GradePoints BETWEEN 0.00 AND 4.00)
);

IF OBJECT_ID('[Project3].[FEE_STRUCTURE]', 'U') IS NULL
CREATE TABLE [Project3].[FEE_STRUCTURE] (
    FeeStructureID INT IDENTITY(1,1) PRIMARY KEY,
    ProgramID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[PROGRAM](ProgramID),
    SemesterID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[SEMESTER](SemesterID),
    TuitionFee DECIMAL(10,2) NOT NULL CHECK (TuitionFee >= 0),
    LabFee DECIMAL(10,2) NOT NULL DEFAULT 0,
    LibraryFee DECIMAL(10,2) NOT NULL DEFAULT 0
);

IF OBJECT_ID('[Project3].[FEE_VOUCHER]', 'U') IS NULL
CREATE TABLE [Project3].[FEE_VOUCHER] (
    VoucherID INT IDENTITY(1,1) PRIMARY KEY,
    VoucherNo NVARCHAR(40) NOT NULL UNIQUE,
    StudentID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[STUDENT](StudentID),
    SemesterID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[SEMESTER](SemesterID),
    IssueDate DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    DueDate DATE NOT NULL,
    TotalAmount DECIMAL(10,2) NOT NULL CHECK (TotalAmount >= 0),
    Status NVARCHAR(20) NOT NULL DEFAULT 'Unpaid' CHECK (Status IN ('Paid', 'Unpaid', 'Overdue'))
);

IF OBJECT_ID('[Project3].[FEE_PAYMENT]', 'U') IS NULL
CREATE TABLE [Project3].[FEE_PAYMENT] (
    PaymentID INT IDENTITY(1,1) PRIMARY KEY,
    VoucherID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[FEE_VOUCHER](VoucherID),
    PaymentDate DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    PaidAmount DECIMAL(10,2) NOT NULL CHECK (PaidAmount > 0),
    PaymentMethod NVARCHAR(30) NOT NULL,
    TransactionRef NVARCHAR(80) NULL
);

IF OBJECT_ID('[Project3].[SCHOLARSHIP]', 'U') IS NULL
CREATE TABLE [Project3].[SCHOLARSHIP] (
    ScholarshipID INT IDENTITY(1,1) PRIMARY KEY,
    ScholarshipCode NVARCHAR(25) NOT NULL UNIQUE,
    ScholarshipName NVARCHAR(120) NOT NULL,
    ScholarshipType NVARCHAR(40) NOT NULL CHECK (ScholarshipType IN ('Merit', 'Need-Based', 'Sports', 'Dean Honor')),
    DiscountPercent DECIMAL(5,2) NOT NULL CHECK (DiscountPercent BETWEEN 1 AND 100),
    MinGPA DECIMAL(3,2) NOT NULL DEFAULT 0.00
);

IF OBJECT_ID('[Project3].[STUDENT_SCHOLARSHIP]', 'U') IS NULL
CREATE TABLE [Project3].[STUDENT_SCHOLARSHIP] (
    AwardID INT IDENTITY(1,1) PRIMARY KEY,
    StudentID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[STUDENT](StudentID),
    ScholarshipID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[SCHOLARSHIP](ScholarshipID),
    SemesterID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[SEMESTER](SemesterID),
    AwardDate DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    Status NVARCHAR(20) NOT NULL DEFAULT 'Active' CHECK (Status IN ('Active', 'Revoked', 'Expired')),
    CONSTRAINT UQ_Project3_STU_SCHOL UNIQUE (StudentID, ScholarshipID, SemesterID)
);

IF OBJECT_ID('[Project3].[BOOK]', 'U') IS NULL
CREATE TABLE [Project3].[BOOK] (
    BookID INT IDENTITY(1,1) PRIMARY KEY,
    ISBN NVARCHAR(25) NOT NULL UNIQUE,
    Title NVARCHAR(200) NOT NULL,
    Author NVARCHAR(150) NOT NULL,
    Publisher NVARCHAR(120),
    PublishYear INT,
    Category NVARCHAR(60)
);

IF OBJECT_ID('[Project3].[BOOK_COPY]', 'U') IS NULL
CREATE TABLE [Project3].[BOOK_COPY] (
    CopyID INT IDENTITY(1,1) PRIMARY KEY,
    BookID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[BOOK](BookID),
    AccessionNo NVARCHAR(40) NOT NULL UNIQUE,
    ShelfLocation NVARCHAR(40),
    CopyStatus NVARCHAR(25) NOT NULL DEFAULT 'Available' CHECK (CopyStatus IN ('Available', 'Issued', 'Damaged'))
);

IF OBJECT_ID('[Project3].[BOOK_ISSUE]', 'U') IS NULL
CREATE TABLE [Project3].[BOOK_ISSUE] (
    IssueID INT IDENTITY(1,1) PRIMARY KEY,
    CopyID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[BOOK_COPY](CopyID),
    PersonID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[PERSON](PersonID),
    IssueDate DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    DueDate DATE NOT NULL,
    ReturnDate DATE NULL,
    FineAmount DECIMAL(8,2) NOT NULL DEFAULT 0 CHECK (FineAmount >= 0)
);

IF OBJECT_ID('[Project3].[ASSIGNMENT]', 'U') IS NULL
CREATE TABLE [Project3].[ASSIGNMENT] (
    AssignmentID INT IDENTITY(1,1) PRIMARY KEY,
    OfferingID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[COURSE_OFFERING](OfferingID),
    FacultyID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[FACULTY](FacultyID),
    Title NVARCHAR(150) NOT NULL,
    Description NVARCHAR(MAX) NULL,
    AttachmentRef NVARCHAR(255) NULL,
    TotalMarks DECIMAL(6,2) NOT NULL DEFAULT 10.00 CHECK (TotalMarks > 0),
    Deadline DATETIME NOT NULL,
    CreatedAt DATETIME NOT NULL DEFAULT GETDATE()
);

IF OBJECT_ID('[Project3].[ASSIGNMENT_SUBMISSION]', 'U') IS NULL
CREATE TABLE [Project3].[ASSIGNMENT_SUBMISSION] (
    SubmissionID INT IDENTITY(1,1) PRIMARY KEY,
    AssignmentID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[ASSIGNMENT](AssignmentID),
    StudentID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[STUDENT](StudentID),
    SolutionText NVARCHAR(MAX) NOT NULL,
    FileRef NVARCHAR(255) NULL,
    SubmittedAt DATETIME NOT NULL DEFAULT GETDATE(),
    MarksObtained DECIMAL(6,2) NULL,
    CONSTRAINT UQ_Project3_ASSIGN_SUB UNIQUE (AssignmentID, StudentID)
);

IF OBJECT_ID('[Project3].[LECTURE_NOTE]', 'U') IS NULL
CREATE TABLE [Project3].[LECTURE_NOTE] (
    LectureID INT IDENTITY(1,1) PRIMARY KEY,
    OfferingID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[COURSE_OFFERING](OfferingID),
    FacultyID INT NOT NULL FOREIGN KEY REFERENCES [Project3].[FACULTY](FacultyID),
    LectureTitle NVARCHAR(150) NOT NULL,
    TopicSummary NVARCHAR(MAX) NULL,
    FileRef NVARCHAR(255) NOT NULL,
    UploadedAt DATETIME NOT NULL DEFAULT GETDATE()
);
GO

-- ==========================================================
-- STEP 3: POPULATE 8 DEPARTMENTS & 8 DEGREE PROGRAMS
-- ==========================================================
INSERT INTO [Project3].[DEPARTMENT] (DeptCode, DeptName, Building)
SELECT v.DeptCode, v.DeptName, v.Building
FROM (VALUES
    ('CS',  'Computer Science',        'Main Block'),
    ('SE',  'Software Engineering',    'Iqbal Block'),
    ('EE',  'Electrical Engineering',  'Quaid Block'),
    ('AI',  'Artificial Intelligence', 'Jinnah Block'),
    ('DS',  'Data Science',            'Sir Syed Block'),
    ('CYS', 'Cyber Security',          'Tech Block'),
    ('BBA', 'Business Administration', 'Management Block'),
    ('PSY', 'Psychology',              'Humanities Block')
) AS v(DeptCode, DeptName, Building)
WHERE NOT EXISTS (SELECT 1 FROM [Project3].[DEPARTMENT] d WHERE d.DeptCode = v.DeptCode);

INSERT INTO [Project3].[PROGRAM] (DeptID, ProgramCode, ProgramName, DegreeLevel, TotalCreditHours)
SELECT d.DeptID, v.ProgramCode, v.ProgramName, 'Undergraduate', v.Credits
FROM (VALUES
    ('CS',  'BSCS',  'BS Computer Science',        130),
    ('SE',  'BSSE',  'BS Software Engineering',    132),
    ('EE',  'BSEE',  'BS Electrical Engineering',  136),
    ('AI',  'BSAI',  'BS Artificial Intelligence', 132),
    ('DS',  'BSDS',  'BS Data Science',            130),
    ('CYS', 'BSCYS', 'BS Cyber Security',          132),
    ('BBA', 'BBA',   'Bachelor of Business Admin', 134),
    ('PSY', 'BSPSY', 'BS Psychology',              128)
) AS v(DeptCode, ProgramCode, ProgramName, Credits)
JOIN [Project3].[DEPARTMENT] d ON d.DeptCode = v.DeptCode
WHERE NOT EXISTS (SELECT 1 FROM [Project3].[PROGRAM] p WHERE p.ProgramCode = v.ProgramCode);
GO

-- ==========================================================
-- STEP 4: POPULATE ALL 15 FACULTY MEMBERS (FAC-001 .. FAC-015)
-- ==========================================================
INSERT INTO [Project3].[PERSON] (CNIC, FirstName, LastName, Gender, DateOfBirth, Email, Phone, Address, PersonType)
SELECT v.CNIC, v.FName, v.LName, v.Gender, '1981-05-12', v.Email, v.Phone, 'Islamabad', 'Faculty'
FROM (VALUES
    ('61101-6666666-6', 'Dr. Usman',    'Ahmed',    'Male',   'usman.ahmed@uni.edu.pk',    '0305-6789001'),
    ('61101-7777777-7', 'Dr. Sana',     'Malik',    'Female', 'sana.malik@uni.edu.pk',     '0305-6789002'),
    ('61101-7777778-8', 'Dr. Tariq',    'Mahmood',  'Male',   'tariq.mahmood@uni.edu.pk',  '0305-6789003'),
    ('61101-7777779-9', 'Prof. Ayesha', 'Siddiqui', 'Female', 'ayesha.fac@uni.edu.pk',     '0305-6789004'),
    ('61101-7777780-1', 'Dr. Bilal',    'Rauf',     'Male',   'bilal.rauf@uni.edu.pk',     '0305-6789005'),
    ('61101-7777781-2', 'Dr. Hina',     'Javed',    'Female', 'hina.javed@uni.edu.pk',     '0305-6789006'),
    ('61101-7777782-3', 'Dr. Kamran',   'Qureshi',  'Male',   'kamran.qureshi@uni.edu.pk', '0305-6789007'),
    ('61101-7777783-4', 'Prof. Nadia',  'Zafar',    'Female', 'nadia.zafar@uni.edu.pk',    '0305-6789008'),
    ('61101-7777784-5', 'Dr. Farhan',   'Ali',      'Male',   'farhan.ali@uni.edu.pk',     '0305-6789009'),
    ('61101-7777785-6', 'Dr. Rabia',    'Aslam',    'Female', 'rabia.aslam@uni.edu.pk',    '0305-6789010'),
    ('61101-7777786-7', 'Prof. Zubair', 'Khan',     'Male',   'zubair.khan@uni.edu.pk',    '0305-6789011'),
    ('61101-7777787-8', 'Dr. Mahnoor',  'Tariq',    'Female', 'mahnoor.tariq@uni.edu.pk',  '0305-6789012'),
    ('61101-7777788-9', 'Dr. Salman',   'Haider',   'Male',   'salman.haider@uni.edu.pk',  '0305-6789013'),
    ('61101-7777789-1', 'Prof. Amna',   'Sheikh',   'Female', 'amna.sheikh@uni.edu.pk',    '0305-6789014'),
    ('61101-7777790-2', 'Dr. Adeel',    'Abbasi',   'Male',   'adeel.abbasi@uni.edu.pk',   '0305-6789015')
) AS v(CNIC, FName, LName, Gender, Email, Phone)
WHERE NOT EXISTS (SELECT 1 FROM [Project3].[PERSON] p WHERE p.CNIC = v.CNIC OR p.Email = v.Email);

;WITH CTE_FacPersons AS (
    SELECT p.PersonID, ROW_NUMBER() OVER (ORDER BY p.PersonID) AS rn
    FROM [Project3].[PERSON] p
    WHERE p.PersonType = 'Faculty'
)
INSERT INTO [Project3].[FACULTY] (PersonID, DeptID, EmployeeNo, Designation, HireDate)
SELECT 
    fp.PersonID,
    ((fp.rn - 1) % 8) + 1,
    'TEMP-FAC-' + CAST(fp.PersonID AS VARCHAR(10)),
    CASE WHEN fp.rn % 3 = 0 THEN 'Professor' WHEN fp.rn % 2 = 0 THEN 'Associate Professor' ELSE 'Assistant Professor' END,
    '2018-08-15'
FROM CTE_FacPersons fp
WHERE fp.rn <= 15
  AND NOT EXISTS (SELECT 1 FROM [Project3].[FACULTY] f WHERE f.PersonID = fp.PersonID);

;WITH CTE_CleanFac AS (
    SELECT FacultyID, ROW_NUMBER() OVER (ORDER BY FacultyID) AS rn
    FROM [Project3].[FACULTY]
)
UPDATE f
SET f.EmployeeNo = 'FAC-' + RIGHT('000' + CAST(cf.rn AS VARCHAR(3)), 3)
FROM [Project3].[FACULTY] f
JOIN CTE_CleanFac cf ON f.FacultyID = cf.FacultyID;
GO

-- ==========================================================
-- STEP 5: POPULATE 50 STUDENTS ACROSS ALL 8 DEPARTMENTS
-- ==========================================================
IF NOT EXISTS (SELECT 1 FROM [Project3].[STUDENT])
BEGIN
    INSERT INTO [Project3].[PERSON] (CNIC, FirstName, LastName, Gender, DateOfBirth, Email, Phone, Address, PersonType) VALUES
    ('61101-1234567-1', 'Yusra',   'Shah',    'Female', '2003-05-14', 'yusra.shah@uni.edu.pk',    '0300-1234567', 'F-6, Islamabad', 'Student'),
    ('61101-1000021-1', 'Daud',    'Mustafa', 'Male',   '2003-04-18', 'daud.mustafa@uni.edu.pk',  '0300-1110021', 'F-8, Islamabad', 'Student'),
    ('61101-2222222-2', 'Ali',     'Raza',    'Male',   '2002-11-20', 'ali.raza@uni.edu.pk',      '0301-2345678', 'Rawalpindi',     'Student'),
    ('61101-3333333-3', 'Ayesha',  'Khan',    'Female', '2003-02-10', 'ayesha.khan@uni.edu.pk',   '0302-3456789', 'G-10, Islamabad','Student'),
    ('61101-4444444-4', 'Hamza',   'Tariq',   'Male',   '2002-08-15', 'hamza.tariq@uni.edu.pk',   '0303-4567890', 'F-10, Islamabad','Student'),
    ('61101-5555555-5', 'Fatima',  'Noor',    'Female', '2004-01-25', 'fatima.noor@uni.edu.pk',   '0304-5678901', 'Rawalpindi',     'Student'),
    ('61101-8888888-8', 'Bilal',   'Hassan',  'Male',   '1990-06-18', 'bilal.admin@uni.edu.pk',   '0307-8901234', 'Rawalpindi',     'Staff');

    DECLARE @i INT = 7;
    WHILE @i <= 50
    BEGIN
        INSERT INTO [Project3].[PERSON] (CNIC, FirstName, LastName, Gender, DateOfBirth, Email, Phone, Address, PersonType)
        VALUES (
            '61101-' + RIGHT('0000000' + CAST(2000000 + @i AS VARCHAR(7)), 7) + '-' + CAST(@i % 9 + 1 AS VARCHAR(1)),
            CASE WHEN @i % 2 = 0 THEN 'Zainab' ELSE 'Omar' END + ' ' + CAST(@i AS VARCHAR(3)),
            CASE WHEN @i % 3 = 0 THEN 'Siddiqui' WHEN @i % 3 = 1 THEN 'Qureshi' ELSE 'Abbasi' END,
            CASE WHEN @i % 2 = 0 THEN 'Female' ELSE 'Male' END,
            '2003-07-15',
            'student' + CAST(@i AS VARCHAR(3)) + '@uni.edu.pk',
            '0300-' + RIGHT('0000000' + CAST(3000000 + @i AS VARCHAR(7)), 7),
            'Islamabad',
            'Student'
        );
        SET @i = @i + 1;
    END

    INSERT INTO [Project3].[STUDENT] (PersonID, ProgramID, RegistrationNo, BatchYear, AdmissionDate, AcademicStatus)
    SELECT 
        p.PersonID,
        1,
        'FA23-UNI-' + RIGHT('000' + CAST(ROW_NUMBER() OVER (ORDER BY p.PersonID) AS VARCHAR(3)), 3),
        2023, '2023-09-01',
        CASE WHEN p.PersonID % 11 = 0 THEN 'Probation' ELSE 'Active' END
    FROM [Project3].[PERSON] p
    WHERE p.PersonType = 'Student';
END

;WITH CTE_Stu AS (
    SELECT StudentID, ROW_NUMBER() OVER (ORDER BY StudentID) AS rn
    FROM [Project3].[STUDENT]
),
CTE_Prog AS (
    SELECT ProgramID, ROW_NUMBER() OVER (ORDER BY ProgramID) AS rn, COUNT(*) OVER() AS cnt
    FROM [Project3].[PROGRAM]
)
UPDATE s
SET s.ProgramID = p.ProgramID
FROM [Project3].[STUDENT] s
JOIN CTE_Stu cs ON s.StudentID = cs.StudentID
JOIN CTE_Prog p ON ((cs.rn - 1) % p.cnt) + 1 = p.rn;
GO

-- ==========================================================
-- STEP 6: SEMESTERS, CLASSROOMS, 30 COURSES (AT LEAST 2 PER FACULTY)
-- ==========================================================
IF NOT EXISTS (SELECT 1 FROM [Project3].[SEMESTER])
BEGIN
    INSERT INTO [Project3].[SEMESTER] (SemesterName, StartDate, EndDate, IsCurrent) VALUES
    ('Spring 2026', '2026-02-01', '2026-06-15', 0),
    ('Fall 2026',   '2026-09-01', '2027-01-20', 1);
END

IF NOT EXISTS (SELECT 1 FROM [Project3].[CLASSROOM])
BEGIN
    INSERT INTO [Project3].[CLASSROOM] (RoomCode, Building, Capacity, RoomType) VALUES
    ('CS-LAB-1', 'Main Block',   50, 'Computer Lab'),
    ('LH-202',   'Iqbal Block',  60, 'Lecture Hall'),
    ('AI-LAB-3', 'Jinnah Block', 45, 'AI Research Lab'),
    ('LH-305',   'Tech Block',   55, 'Lecture Hall');
END

INSERT INTO [Project3].[COURSE] (DeptID, CourseCode, CourseTitle, CreditHours)
SELECT d.DeptID, v.CourseCode, v.CourseTitle, v.Credits
FROM (VALUES
    ('CS',  'CS-101',  'Programming Fundamentals',          4),
    ('CS',  'CS-201',  'Database Management Systems',       4),
    ('CS',  'CS-302',  'Operating Systems',                 3),
    ('CS',  'CS-308',  'Computer Networks',                 3),
    ('SE',  'SE-202',  'Software Engineering',              3),
    ('SE',  'SE-304',  'Software Quality Assurance',        3),
    ('SE',  'SE-312',  'Software Design & Architecture',    3),
    ('SE',  'SE-401',  'DevOps & Cloud Engineering',        3),
    ('EE',  'EE-102',  'Digital Logic Design',              4),
    ('EE',  'EE-205',  'Signals and Systems',               3),
    ('EE',  'EE-301',  'Microprocessor Systems',            4),
    ('EE',  'EE-310',  'Control Systems Engineering',       3),
    ('AI',  'AI-301',  'Artificial Intelligence',           3),
    ('AI',  'AI-402',  'Machine Learning & Deep Learning',  3),
    ('AI',  'AI-315',  'Natural Language Processing',       3),
    ('AI',  'AI-410',  'Computer Vision',                   3),
    ('DS',  'DS-305',  'Data Mining & Analytics',           3),
    ('DS',  'DS-310',  'Big Data Visualization',            3),
    ('DS',  'DS-320',  'Statistical Modeling',              3),
    ('DS',  'DS-405',  'Data Warehousing & BI',             3),
    ('CYS', 'CYS-210', 'Information & Cyber Security',      3),
    ('CYS', 'CYS-315', 'Network & Ethical Hacking',         3),
    ('CYS', 'CYS-320', 'Cryptography & Network Security',   3),
    ('CYS', 'CYS-401', 'Digital Forensics',                 3),
    ('BBA', 'BBA-101', 'Principles of Management',          3),
    ('BBA', 'BBA-204', 'Financial Accounting',              3),
    ('BBA', 'BBA-302', 'Marketing Management',              3),
    ('BBA', 'BBA-315', 'Human Resource Management',         3),
    ('PSY', 'PSY-105', 'Introduction to Psychology',        3),
    ('PSY', 'PSY-210', 'Cognitive & Behavioral Psychology', 3)
) AS v(DeptCode, CourseCode, CourseTitle, Credits)
JOIN [Project3].[DEPARTMENT] d ON d.DeptCode = v.DeptCode
WHERE NOT EXISTS (SELECT 1 FROM [Project3].[COURSE] c WHERE c.CourseCode = v.CourseCode);

DECLARE @SemID INT = (SELECT TOP 1 SemesterID FROM [Project3].[SEMESTER] WHERE IsCurrent = 1);
DECLARE @FacID INT = (SELECT TOP 1 FacultyID FROM [Project3].[FACULTY] ORDER BY FacultyID);
DECLARE @RoomID INT = (SELECT TOP 1 RoomID FROM [Project3].[CLASSROOM] ORDER BY RoomID);

INSERT INTO [Project3].[COURSE_OFFERING] (CourseID, SemesterID, FacultyID, RoomID, SectionName, MaxSeats)
SELECT c.CourseID, @SemID, @FacID, @RoomID, 'Section A', 60
FROM [Project3].[COURSE] c
WHERE NOT EXISTS (
    SELECT 1 FROM [Project3].[COURSE_OFFERING] co WHERE co.CourseID = c.CourseID
);

-- Distribute all 30 courses across 15 faculty members (each teaches >= 2 courses across different departments)
;WITH CTE_Off AS (
    SELECT OfferingID, ROW_NUMBER() OVER (ORDER BY OfferingID) AS rn
    FROM [Project3].[COURSE_OFFERING]
),
CTE_Fac AS (
    SELECT FacultyID, ROW_NUMBER() OVER (ORDER BY FacultyID) AS rn, COUNT(*) OVER() AS cnt
    FROM [Project3].[FACULTY]
)
UPDATE o
SET o.FacultyID = f.FacultyID
FROM [Project3].[COURSE_OFFERING] o
JOIN CTE_Off co ON o.OfferingID = co.OfferingID
JOIN CTE_Fac f ON ((co.rn - 1) % f.cnt) + 1 = f.rn;
GO

-- ==========================================================
-- STEP 7: ENROLLMENTS, ATTENDANCE, MIDTERMS & FINAL GRADES
-- ==========================================================
INSERT INTO [Project3].[ENROLLMENT] (StudentID, OfferingID, EnrollmentDate, Status)
SELECT s.StudentID, co.OfferingID, '2026-09-02', 'Enrolled'
FROM [Project3].[STUDENT] s
JOIN [Project3].[COURSE_OFFERING] co ON ((s.StudentID + co.OfferingID) % 4 = 0)
WHERE NOT EXISTS (
    SELECT 1 FROM [Project3].[ENROLLMENT] e
    WHERE e.StudentID = s.StudentID AND e.OfferingID = co.OfferingID
);

INSERT INTO [Project3].[ATTENDANCE] (EnrollmentID, ClassDate, Status)
SELECT e.EnrollmentID, '2026-12-01',
       CASE WHEN e.EnrollmentID % 7 = 0 THEN 'Absent' WHEN e.EnrollmentID % 11 = 0 THEN 'Late' ELSE 'Present' END
FROM [Project3].[ENROLLMENT] e
WHERE NOT EXISTS (
    SELECT 1 FROM [Project3].[ATTENDANCE] a
    WHERE a.EnrollmentID = e.EnrollmentID AND a.ClassDate = '2026-12-01'
);

INSERT INTO [Project3].[ASSESSMENT] (OfferingID, Title, AssessmentType, TotalMarks, Weightage, DueDate)
SELECT OfferingID, 'Midterm Examination', 'Midterm', 30.00, 30.00, '2026-10-25'
FROM [Project3].[COURSE_OFFERING] co
WHERE NOT EXISTS (
    SELECT 1 FROM [Project3].[ASSESSMENT] a
    WHERE a.OfferingID = co.OfferingID AND a.AssessmentType = 'Midterm'
);

INSERT INTO [Project3].[ASSESSMENT_RESULT] (AssessmentID, EnrollmentID, ObtainedMarks)
SELECT 
    a.AssessmentID,
    e.EnrollmentID,
    CAST(16 + ((e.EnrollmentID * 5 + a.AssessmentID * 3) % 15) AS DECIMAL(6,2))
FROM [Project3].[ENROLLMENT] e
JOIN [Project3].[ASSESSMENT] a ON e.OfferingID = a.OfferingID
WHERE a.AssessmentType = 'Midterm'
  AND NOT EXISTS (
      SELECT 1 FROM [Project3].[ASSESSMENT_RESULT] ar
      WHERE ar.AssessmentID = a.AssessmentID AND ar.EnrollmentID = e.EnrollmentID
  );

INSERT INTO [Project3].[FINAL_GRADE] (EnrollmentID, TotalPercentage, LetterGrade, GradePoints)
SELECT 
    e.EnrollmentID,
    CAST(65 + (e.EnrollmentID % 32) AS DECIMAL(5,2)),
    CASE 
        WHEN (65 + (e.EnrollmentID % 32)) >= 85 THEN 'A'
        WHEN (65 + (e.EnrollmentID % 32)) >= 80 THEN 'A-'
        WHEN (65 + (e.EnrollmentID % 32)) >= 75 THEN 'B+'
        WHEN (65 + (e.EnrollmentID % 32)) >= 70 THEN 'B'
        ELSE 'C+'
    END,
    CASE 
        WHEN (65 + (e.EnrollmentID % 32)) >= 85 THEN 4.00
        WHEN (65 + (e.EnrollmentID % 32)) >= 80 THEN 3.67
        WHEN (65 + (e.EnrollmentID % 32)) >= 75 THEN 3.33
        WHEN (65 + (e.EnrollmentID % 32)) >= 70 THEN 3.00
        ELSE 2.50
    END
FROM [Project3].[ENROLLMENT] e
WHERE NOT EXISTS (SELECT 1 FROM [Project3].[FINAL_GRADE] fg WHERE fg.EnrollmentID = e.EnrollmentID);
GO

-- ==========================================================
-- STEP 8: FEE VOUCHERS, SCHOLARSHIPS, ASSIGNMENTS & LECTURES
-- ==========================================================
INSERT INTO [Project3].[FEE_VOUCHER] (VoucherNo, StudentID, SemesterID, IssueDate, DueDate, TotalAmount, Status)
SELECT 
    'VCH-2026-' + RIGHT('000' + CAST(s.StudentID AS VARCHAR(3)), 3),
    s.StudentID,
    (SELECT TOP 1 SemesterID FROM [Project3].[SEMESTER] WHERE IsCurrent = 1),
    '2026-08-20', '2026-09-05',
    CASE WHEN s.ProgramID IN (1, 4, 5) THEN 75000.00 ELSE 68000.00 END,
    CASE WHEN s.StudentID % 3 = 0 THEN 'Unpaid' ELSE 'Paid' END
FROM [Project3].[STUDENT] s
WHERE NOT EXISTS (
    SELECT 1 FROM [Project3].[FEE_VOUCHER] fv 
    WHERE fv.StudentID = s.StudentID 
       OR fv.VoucherNo = 'VCH-2026-' + RIGHT('000' + CAST(s.StudentID AS VARCHAR(3)), 3)
);

INSERT INTO [Project3].[SCHOLARSHIP] (ScholarshipCode, ScholarshipName, ScholarshipType, DiscountPercent, MinGPA)
SELECT v.Code, v.Name, v.SType, v.Disc, v.GPA
FROM (VALUES
    ('SCH-MERIT-100', 'Chancellor 100% Merit Scholarship', 'Merit',      100.00, 3.85),
    ('SCH-DEAN-50',   'Dean Honor List 50% Waiver',        'Dean Honor',  50.00, 3.50),
    ('SCH-NEED-40',   'HEC Need-Based Financial Aid',      'Need-Based',  40.00, 2.50),
    ('SCH-SPORT-30',  'University Sports Excellence Grant','Sports',      30.00, 2.20)
) AS v(Code, Name, SType, Disc, GPA)
WHERE NOT EXISTS (SELECT 1 FROM [Project3].[SCHOLARSHIP] s WHERE s.ScholarshipCode = v.Code);

INSERT INTO [Project3].[STUDENT_SCHOLARSHIP] (StudentID, ScholarshipID, SemesterID, AwardDate, Status)
SELECT 
    s.StudentID,
    ((s.StudentID - 1) % 4) + 1,
    (SELECT TOP 1 SemesterID FROM [Project3].[SEMESTER] WHERE IsCurrent = 1),
    '2026-09-10',
    'Active'
FROM [Project3].[STUDENT] s
WHERE s.StudentID <= 16
  AND NOT EXISTS (
      SELECT 1 FROM [Project3].[STUDENT_SCHOLARSHIP] ss WHERE ss.StudentID = s.StudentID
  );

IF NOT EXISTS (SELECT 1 FROM [Project3].[ASSIGNMENT])
BEGIN
    INSERT INTO [Project3].[ASSIGNMENT] (OfferingID, FacultyID, Title, Description, AttachmentRef, TotalMarks, Deadline)
    SELECT TOP 1 co.OfferingID, co.FacultyID,
           'Assignment 1: ER Diagram & 3NF Normalization',
           'Design a normalized 3NF relational schema for a university portal.',
           'Assign1_DBMS_3NF.pdf', 15.00, DATEADD(DAY, 2, GETDATE())
    FROM [Project3].[COURSE_OFFERING] co ORDER BY co.OfferingID;

    INSERT INTO [Project3].[ASSIGNMENT] (OfferingID, FacultyID, Title, Description, AttachmentRef, TotalMarks, Deadline)
    SELECT TOP 1 co.OfferingID, co.FacultyID,
           'Assignment 2: SQL Joins, CTEs & Stored Procedures',
           'Write SQL queries using CTEs, aggregations, and constraints.',
           'Assign2_SQL_Queries.docx', 20.00, DATEADD(DAY, 5, GETDATE())
    FROM (SELECT TOP 2 OfferingID, FacultyID FROM [Project3].[COURSE_OFFERING] ORDER BY OfferingID) co
    ORDER BY co.OfferingID DESC;
END

IF NOT EXISTS (SELECT 1 FROM [Project3].[LECTURE_NOTE])
BEGIN
    INSERT INTO [Project3].[LECTURE_NOTE] (OfferingID, FacultyID, LectureTitle, TopicSummary, FileRef)
    SELECT TOP 1 co.OfferingID, co.FacultyID,
           'Lecture 01: Introduction to Relational Databases & 3NF',
           'Covers keys, functional dependencies, 1NF, 2NF, and 3NF normalization.',
           'Lec01_DBMS_3NF_Notes.pdf'
    FROM [Project3].[COURSE_OFFERING] co ORDER BY co.OfferingID;

    INSERT INTO [Project3].[LECTURE_NOTE] (OfferingID, FacultyID, LectureTitle, TopicSummary, FileRef)
    SELECT TOP 1 co.OfferingID, co.FacultyID,
           'Lecture 02: Software Requirement Engineering & UML',
           'Functional vs non-functional requirements, use cases, and SDLC models.',
           'Lec02_SE_Requirements.pptx'
    FROM (SELECT TOP 2 OfferingID, FacultyID FROM [Project3].[COURSE_OFFERING] ORDER BY OfferingID) co
    ORDER BY co.OfferingID DESC;
END
GO

-- ==========================================================
-- STEP 9: VERIFICATION OUTPUT
-- ==========================================================
SELECT f.EmployeeNo AS [Faculty ID], p.FirstName + ' ' + p.LastName AS [Faculty Name],
       COUNT(co.OfferingID) AS [Courses Count],
       STRING_AGG(c.CourseCode + ' (' + d.DeptCode + ')', ', ') AS [Assigned Courses & Departments]
FROM [Project3].[FACULTY] f
JOIN [Project3].[PERSON] p ON f.PersonID = p.PersonID
JOIN [Project3].[COURSE_OFFERING] co ON f.FacultyID = co.FacultyID
JOIN [Project3].[COURSE] c ON co.CourseID = c.CourseID
JOIN [Project3].[DEPARTMENT] d ON c.DeptID = d.DeptID
GROUP BY f.FacultyID, f.EmployeeNo, p.FirstName, p.LastName
ORDER BY f.FacultyID;
GO