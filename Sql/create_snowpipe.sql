CREATE OR REPLACE PIPE EMPLOYEE_SNOWPIPE
AUTO_INGEST = TRUE
AS
COPY INTO Employee_Data
FROM @EMPLOYEE_S3_STAGE
FILE_FORMAT = (
    FORMAT_NAME = Employee_CSV_Format
);

SHOW PIPES;

DESC PIPE EMPLOYEE_SNOWPIPE;



---Load your existing CSV--------
ALTER PIPE EMPLOYEE_SNOWPIPE REFRESH;


----This discovers eligible files already present in the stage (normally files from the previous seven days) and queues them for ingestion.---

--Verify--
SELECT COUNT(*)
FROM Employee_Data;

----check whether the executionState and lastIngestedFilePath----
SELECT SYSTEM$PIPE_STATUS(
    'EMPLOYEEDB.EMPLOYEESCHEMA.EMPLOYEE_SNOWPIPE'
);

SHOW PIPES;

DESC PIPE EMPLOYEE_SNOWPIPE;

DESC PIPE EMPLOYEE_SNOWPIPE;

ALTER PIPE EMPLOYEE_SNOWPIPE REFRESH;

---Loading status---
SELECT SYSTEM$PIPE_STATUS(
    'EMPLOYEEDB.EMPLOYEESCHEMA.EMPLOYEE_SNOWPIPE'
);

--------Check snowpipe loading history---

SELECT *
FROM TABLE(
    INFORMATION_SCHEMA.COPY_HISTORY(
        TABLE_NAME => 'EMPLOYEE_DATA',
        START_TIME => DATEADD('HOUR', -2, CURRENT_TIMESTAMP())
    )
);