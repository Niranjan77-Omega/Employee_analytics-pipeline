--making a copy of existing table--

USE DATABASE EmployeeDB;
USE SCHEMA EmployeeSchema;

CREATE TABLE Employee_Data_Backup
CLONE Employee_Data;

---checking missing values in each column---------
SELECT
    COUNT(*) AS Total_Rows,

    COUNT_IF(Education IS NULL) AS Missing_Education,
    COUNT_IF(JoiningYear IS NULL) AS Missing_JoiningYear,
    COUNT_IF(City IS NULL) AS Missing_City,
    COUNT_IF(PaymentTier IS NULL) AS Missing_PaymentTier,
    COUNT_IF(Age IS NULL) AS Missing_Age,
    COUNT_IF(Gender IS NULL) AS Missing_Gender,
    COUNT_IF(EverBenched IS NULL) AS Missing_EverBenched,
    COUNT_IF(ExperienceInCurrentDomain IS NULL) AS Missing_Experience,
    COUNT_IF(LeaveOrNot IS NULL) AS Missing_LeaveOrNot

FROM Employee_Data;

--------------------Check duplicates records----------
SELECT
    Education,
    JoiningYear,
    City,
    PaymentTier,
    Age,
    Gender,
    EverBenched,
    ExperienceInCurrentDomain,
    LeaveOrNot,
    COUNT(*) AS Duplicate_Count
FROM Employee_Data
GROUP BY
    Education,
    JoiningYear,
    City,
    PaymentTier,
    Age,
    Gender,
    EverBenched,
    ExperienceInCurrentDomain,
    LeaveOrNot
HAVING COUNT(*) > 1
ORDER BY Duplicate_Count DESC;


---//chances of having two different employees have same features is there bcs this dataset have no employee id//-----



---------check whether the columns contain unexpected values.------

-- Education categories
SELECT DISTINCT Education
FROM Employee_Data;

-- City categories
SELECT DISTINCT City
FROM Employee_Data;

-- Gender categories
SELECT DISTINCT Gender
FROM Employee_Data;

-- EverBenched categories
SELECT DISTINCT EverBenched
FROM Employee_Data;

-- Payment tiers
SELECT DISTINCT PaymentTier
FROM Employee_Data;

-- Leave status
SELECT DISTINCT LeaveOrNot
FROM Employee_Data;


----- checking empty strings in each columns----

SELECT
    COUNT_IF(TRIM(Education) = '') AS Empty_Education,
    COUNT_IF(TRIM(City) = '') AS Empty_City,
    COUNT_IF(TRIM(Gender) = '') AS Empty_Gender,
    COUNT_IF(TRIM(EverBenched) = '') AS Empty_EverBenched
FROM Employee_Data;


----Finding the minimum and maximmum value of each column(for specifying the range)---------

SELECT
    MIN(Age) AS Minimum_Age,
    MAX(Age) AS Maximum_Age,

    MIN(JoiningYear) AS Earliest_JoiningYear,
    MAX(JoiningYear) AS Latest_JoiningYear,

    MIN(ExperienceInCurrentDomain) AS Minimum_Experience,
    MAX(ExperienceInCurrentDomain) AS Maximum_Experience

FROM Employee_Data;

---Check text inconsistencies---


SELECT DISTINCT
    Education,
    City,
    Gender,
    EverBenched
FROM Employee_Data
ORDER BY Education, City;


--check invalid values-------
SELECT
    COUNT_IF(PaymentTier NOT IN (1, 2, 3)) AS Invalid_Payment_Tier,
    COUNT_IF(LeaveOrNot NOT IN (0, 1)) AS Invalid_Leave_Status,
    COUNT_IF(EverBenched NOT IN ('Yes', 'No')) AS Invalid_Bench_Status
FROM Employee_Data;



---creating another table which have the cleaned values and checking with og table which both of the ooutput is same------
CREATE OR REPLACE TABLE Employee_Data_Cleaned AS
SELECT
    TRIM(Education) AS Education,
    JoiningYear,
    TRIM(City) AS City,
    PaymentTier,
    Age,
    TRIM(Gender) AS Gender,
    TRIM(EverBenched) AS EverBenched,
    ExperienceInCurrentDomain,
    LeaveOrNot
FROM Employee_Data;


SELECT
    (SELECT COUNT(*) FROM Employee_Data) AS Original_Count,
    (SELECT COUNT(*) FROM Employee_Data_Cleaned) AS Cleaned_Count;


 --------   both  Original_Count and cleaned count are the same-----
                            --4653-- 


----Employee data analysis (KPI)----------- 

--Verifying data----

USE WAREHOUSE EMPLOYEE_WH;
USE DATABASE EmployeeDB;
USE SCHEMA EmployeeSchema;

SELECT COUNT(*)
FROM Employee_Data;


---total employees---:=4653
SELECT COUNT(*) AS TOTAL_EMPLOYEES
FROM Employee_Data;

---Average employee Age---:-29.39
SELECT ROUND(AVG(Age), 2) AS AVG_AGE
FROM Employee_Data;

--- employees who left-----:=1600
SELECT COUNT(*) AS EMPLOYEES_LEFT
FROM Employee_Data
WHERE LeaveOrNot = 1;


---Employee who left----:=34.39
SELECT
    ROUND(AVG(LeaveOrNot) * 100, 2)
    AS ATTRITION_RATE
FROM Employee_Data;

-------Employee attrition rate---------:=2.91

SELECT
    ROUND(AVG(ExperienceInCurrentDomain), 2)
    AS AVG_EXPERIENCE
FROM Employee_Data;


--------Average experience-----------:=2.91
SELECT
    ROUND(AVG(ExperienceInCurrentDomain), 2)
    AS AVG_EXPERIENCE
FROM Employee_Data;

--------Education-wise attrition---------

SELECT
    Education,
    COUNT(*) AS TOTAL_EMPLOYEES,
    ROUND(AVG(LeaveOrNot)*100,2) AS ATTRITION_RATE
FROM Employee_Data
GROUP BY Education;


---Bachelors=3601,Attrition_Rate=31.35
---PHD=179,Attrition_Rate=25.14
---Masters=873,Attrition_Rate=48.80