CREATE DATABASE Healthcare_DW
USE Healthcare_DW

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
--====================================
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
--====================================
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
--====================================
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
--====================================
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
--====================================
SELECT * FROM patients
SELECT * FROM encounters
SELECT * FROM allergies
SELECT * FROM conditions
SELECT * FROM medications
truncate table medications