--Dim_Insurance & Condition_Name & Allergen_Reaction_Type in database health_careDB
CREATE DATABASE health_careDB
USE health_careDB

CREATE TABLE Dim_Insurance (
	Insurance_ID INT PRIMARY KEY,
	Insurance_Name VARCHAR(50)
)

INSERT INTO Dim_Insurance VALUES 
(1, 'uninsured'),
(2, 'medicaid'),
(3,'public'),
(4,'medicare'),
(5,'private'),
(-1, 'unknown')

SELECT * FROM Dim_Insurance
--==================================================

CREATE TABLE Condition_Name (
	Condition_Name_ID INT PRIMARY KEY,
	Condition_Name_OPT VARCHAR(50)
)

INSERT INTO Condition_Name VALUES
(-1, 'unknown'),
(1, 'anaphylaxis'),
(2, 'drug allergy'),
(3,'urticaria'),
(4,'food allergy'),
(5,'seasonal allergic rhinitis'),
(6, 'allergic rhinitis'),
(7, 'allergic asthma'),
(8, 'allergic conjunctivitis')

SELECT * FROM Condition_Name
--==================================================

CREATE TABLE Allergen_Reaction_Type (
	Allergen_Reaction_Type_ID INT PRIMARY KEY,
	Allergen_Reaction_Type_OPT VARCHAR(50)
)

INSERT INTO Allergen_Reaction_Type VALUES 
(1, 'wheezing'),
(2, 'skin rash'),
(3,'nasal congestion'),
(4,'swelling'),
(5,'anaphylaxis'),
(6, 'itching'),
(7, 'shortness of breath'),
(8, 'hives'),
(9, 'eye irritation'),
(10, 'sneezing'),
(-1, 'unknown')

SELECT * FROM Allergen_Reaction_Type
--==================================================
--==================================================
--==================================================


CREATE DATABASE Patients
USE Patients
CREATE TABLE patients(
	Patient_ID VARCHAR(50) PRIMARY KEY,
	First_Name VARCHAR(50),
	Last_Name VARCHAR(50),
	Gender VARCHAR(50),
	Birth_Date DATE,
	Blood_Type VARCHAR(50),
	City VARCHAR(50),
	State VARCHAR(50),
	Insurance_Type VARCHAR(50),
	Registration_Date DATE
)
SELECT * FROM patients
TRUNCATE TABLE patients
--==================================================

CREATE DATABASE Encounters
USE Encounters
CREATE TABLE encounters(
	Encounter_ID VARCHAR(50) PRIMARY KEY,
	Patient_ID VARCHAR(50) ,
	Encounter_Date DATE,
	Encounter_Type VARCHAR(50),
	Department VARCHAR(50),
	Chief_complaint VARCHAR(50),
	Severity_level VARCHAR(50),
	Physician_ID VARCHAR(50),
	Discharge_Date DATE,
	Visit_Status VARCHAR(50)
)
SELECT * FROM encounters
TRUNCATE TABLE encounters
--==================================================

CREATE DATABASE Allergies
USE Allergies
CREATE TABLE allergies(
	Allergy_ID VARCHAR(50) PRIMARY KEY,
	Encounter_ID VARCHAR(50),
	Patient_ID VARCHAR(50),
	Allergen_Name VARCHAR(50),
	Allergen_Category VARCHAR(50),
	Reaction_Type VARCHAR(50),
	Severity VARCHAR(50),
	Onset_Date DATE,
	Allergy_Status VARCHAR(50),
	Exposure_Source VARCHAR(50),
	Previous_Exposure VARCHAR(50),
)
SELECT * FROM allergies
TRUNCATE TABLE allergies
--==================================================

CREATE DATABASE Conditions
USE Conditions
CREATE TABLE conditions (
    Condition_ID VARCHAR(50) primary key,
    Encounter_ID VARCHAR(50),
    Patient_ID   VARCHAR(50),
    Condition_Name VARCHAR(50),
    Condition_Code VARCHAR(50),
    Condition_Category VARCHAR(50),
    Diagnosis_Date DATE,
    Diagnosis_Status VARCHAR(50),
    Notes VARCHAR(255),
);

SELECT * FROM conditions
TRUNCATE TABLE conditions
--==================================================
CREATE DATABASE Medications
USE Medications
CREATE TABLE medications(
	Medication_ID varchar(50) primary key,
	Encounter_ID varchar(50),
	Patient_ID varchar(50),
	Medication_Name varchar(50),
	Medication_Category varchar(50),
	Dosage varchar(50),
	Route varchar(50),
	Start_Date date,
	End_Date date,
	Treatment_Response varchar(50),
	Side_Effects varchar(50)
)

SELECT * FROM medications
TRUNCATE TABLE medications