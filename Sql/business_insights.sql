---city wise attrition-----

SELECT
    City,
    COUNT(*) AS TOTAL_EMPLOYEES,
    SUM(LeaveOrNot) AS EMPLOYEES_LEFT,
    ROUND(AVG(LeaveOrNot)*100,2) AS ATTRITION_RATE
FROM Employee_Data
GROUP BY City
ORDER BY ATTRITION_RATE DESC;

--Pune=50.39
--New_Delhi=31.63
--Banglore=26.71


---payment wise attrirtion--
SELECT
    PaymentTier,
    COUNT(*) AS TOTAL_EMPLOYEES,
    ROUND(AVG(LeaveOrNot)*100,2) AS ATTRITION_RATE
FROM Employee_Data
GROUP BY PaymentTier
ORDER BY ATTRITION_RATE DESC;

---Payment-tier--

--1=36.63
--2=59.91
--3=27.52


--Bench wise attrirtion---

SELECT
    EverBenched,
    COUNT(*) AS TOTAL_EMPLOYEES,
    ROUND(AVG(LeaveOrNot)*100,2) AS ATTRITION_RATE
FROM Employee_Data
GROUP BY EverBenched;

--No--:=33.13
--Yes--:=45.40