---create warehouse--
CREATE OR REPLACE WAREHOUSE EMPLOYEE_WH
WITH
    WAREHOUSE_SIZE = 'XSMALL'
    AUTO_SUSPEND = 60
    AUTO_RESUME = TRUE
    INITIALLY_SUSPENDED = TRUE;

USE WAREHOUSE EMPLOYEE_WH;

--CREATE database n table---
CREATE OR REPLACE DATABASE EmployeeDB;

USE DATABASE EmployeeDB;

CREATE OR REPLACE SCHEMA EmployeeSchema;

USE SCHEMA EmployeeSchema;



CREATE OR REPLACE TABLE Employee_Data (
    Education VARCHAR(50),
    JoiningYear INT,
    City VARCHAR(50),
    PaymentTier INT,
    Age INT,
    Gender VARCHAR(10),
    EverBenched VARCHAR(10),
    ExperienceInCurrentDomain INT,
    LeaveOrNot INT
);
SELECT * FROM Employee_Data LIMIT 5;
---create file format----

CREATE OR REPLACE FILE FORMAT Employee_CSV_Format
TYPE = CSV
FIELD_DELIMITER = ','
SKIP_HEADER = 1
FIELD_OPTIONALLY_ENCLOSED_BY = '"';