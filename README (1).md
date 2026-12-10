# AWS-Data Redundancy Removal System

**An AWS-Powered Data Validation and Redundancy Detection System**

ClearRecord is a cloud-based data validation application built using AWS services. It accepts user records through a web interface, processes them using AWS Lambda, and stores validated records in Amazon DynamoDB.

The system checks whether a submitted record is new, an exact duplicate, or a different record using an existing ID. It helps identify duplicate entries and prevents accidental overwriting of existing records.

---

## 1. Project Overview

In many applications, duplicate or inconsistent records can affect data quality and reliability.

ClearRecord addresses this problem through a serverless AWS architecture.

Users enter four fields:

- Data ID
- Name
- Email Address
- City

The application sends the submitted information to an API Gateway endpoint. AWS Lambda processes the request and checks the existing record in DynamoDB.

Based on the comparison, the system returns one of three results:

| Result | Meaning |
|---|---|
| UNIQUE | The Data ID does not exist. A new record is stored. |
| DUPLICATE | The Data ID exists and all submitted details match. |
| FALSE POSITIVE | The Data ID exists, but one or more submitted details differ. |

---

## 2. AWS Architecture

### Architecture Components

1. **HTML, CSS and JavaScript Frontend** – Provides the user interface and submits records.
2. **Amazon API Gateway** – Receives HTTP POST requests from the frontend.
3. **AWS Lambda (Python)** – Validates input, checks existing records, and determines the result.
4. **Amazon DynamoDB** – Stores records and provides existing data for comparison.
5. **AWS IAM** – Controls Lambda's permissions to access DynamoDB.

### Architecture Flow

```text
       User
        |
        v
  ClearRecord Website
   (HTML, CSS, JS)
        |
        | HTTP POST /data
        v
   Amazon API Gateway
        |
        v
    AWS Lambda
 (Python Validation)
        |
        v
  Amazon DynamoDB
  (DataRedundancyDB)
        |
        v
  Record Comparison
        |
   +----+---------+
   |      |       |
   v      v       v
 UNIQUE DUPLICATE FALSE POSITIVE
   |      |       |
   +------+-------+
          |
          v
     API Response
          |
          v
    Website Result
```

---

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| HTML5 | Website structure |
| CSS3 | Website styling and responsive layout |
| JavaScript | Form handling and API communication |
| Amazon API Gateway | HTTP API endpoint |
| AWS Lambda | Serverless backend processing |
| Python | Validation and comparison logic |
| Amazon DynamoDB | NoSQL database |
| AWS IAM | Access management |

---

## 4. How the System Works

### Step 1 – User Submits a Record

The user enters a Data ID, name, email address, and city through the ClearRecord website.

JavaScript collects the form values and sends them as JSON to the API Gateway endpoint.

### Step 2 – API Gateway Receives the Request

API Gateway receives the HTTP POST request through the `/data` route and invokes the connected Lambda function.

### Step 3 – Lambda Validates the Input

The Lambda function checks whether all four required fields are present.

If any required field is missing, the function returns an error response.

### Step 4 – DynamoDB Record Lookup

Lambda searches the `DataRedundancyDB` table using the submitted `dataId` as its partition key.

### Step 5 – Record Classification

The system compares the submitted information with the existing DynamoDB record.

#### A. UNIQUE Record

**Condition:** The submitted Data ID does not exist in DynamoDB.

- Lambda identifies it as a new record.
- The record is inserted into DynamoDB.
- The system returns `UNIQUE`.

Example:

| Field | Submitted value |
|---|---|
| Data ID | 1004 |
| Name | Kalam |
| Email | kalam@example.com |
| City | Chennai |

If Data ID `1003` does not exist, the record is stored successfully.

**Response:**

```json
{
  "status": "UNIQUE",
  "message": "New unique record added."
}
```

#### B. DUPLICATE Record

**Condition:** The Data ID already exists and the name, email, and city all match the existing record.

- Lambda retrieves the existing record.
- It compares all three details without considering letter case.
- If all details match, the system identifies an exact duplicate.
- No new record is inserted.

Example:

Existing record:

```json
{
  "dataId": "1001",
  "name": "MdAshif",
  "email": "mdashif@gmail.com",
  "city": "Coimbatore"
}
```

Submitted record:

```json
{
  "dataId": "1001",
  "name": "MdAshif",
  "email": "mdashif@gmail.com",
  "city": "Coimbatore"
}
```

**Response:**

```json
{
  "status": "DUPLICATE",
  "message": "Confirmed duplicate record."
}
```

#### C. FALSE POSITIVE

**Condition:** The Data ID already exists, but one or more submitted details differ from the existing record.

A matching Data ID alone is not enough to classify a record as an exact duplicate.

The system compares the name, email, and city before making the classification.

Example:

Existing record:

```json
{
  "dataId": "1001",
  "name": "MdAshif",
  "email": "mdashif@gmail.com",
  "city": "Coimbatore"
}
```

Submitted record:

```json
{
  "dataId": "1001",
  "name": "Rahul",
  "email": "rahul@example.com",
  "city": "Chennai"
}
```

The Data ID exists, but the other details are different.

**Response:**

```json
{
  "status": "FALSE_POSITIVE",
  "message": "Different details detected. Not a confirmed duplicate."
}
```

The existing record is not overwritten, and the submitted record is not inserted.

**Why is this important?**

It prevents the application from treating every repeated Data ID as an exact duplicate. It distinguishes matching records from records that share an ID but contain different information.

---

## 5. Database Design

**Database:** Amazon DynamoDB

**Table name:** `DataRedundancyDB`

**Partition key:** `dataId`

**Key type:** String

Example database record:

```json
{
  "dataId": "1001",
  "name": "MdAshif",
  "email": "mdashif@gmail.com",
  "city": "Coimbatore",
  "status": "UNIQUE"
}
```

The `dataId` field is used to retrieve the existing record. The other fields are compared to classify the submitted record.

---

## 6. Backend Logic

The AWS Lambda function is developed using Python and Boto3.

Its main responsibilities are:

- Parse incoming API requests.
- Validate required fields.
- Retrieve existing records from DynamoDB.
- Compare submitted and existing details.
- Classify records as UNIQUE, DUPLICATE, or FALSE POSITIVE.
- Insert new records only when the Data ID does not already exist.
- Return JSON responses to API Gateway.

The database insertion uses a conditional expression:

```python
ConditionExpression="attribute_not_exists(dataId)"
```

This helps prevent an existing item from being overwritten by the insertion operation.

---

## 7. Frontend Features

The ClearRecord website includes:

- Clean and responsive user interface.
- Record submission form.
- Required-field validation.
- Email input validation.
- API Gateway integration.
- Dynamic result messages.
- Separate result styles for UNIQUE, DUPLICATE, FALSE POSITIVE, and ERROR.
- Loading state while the API request is being processed.

The frontend uses JavaScript `fetch()` to communicate with the AWS API.

---

## 8. API Configuration

**API type:** Amazon API Gateway HTTP API

**Route:** `POST /data`

**Integration:** AWS Lambda – `DataRedundancyValidator`

**Region:** `ap-south-2`

**Request format:**

```json
{
  "dataId": "1003",
  "name": "Rahul",
  "email": "rahul@example.com",
  "city": "Chennai"
}
```

The website sends this JSON payload to the deployed API endpoint.

---

## 9. Testing Scenarios

The following test cases demonstrate the system's classification logic.

| Test | Input condition | Expected result |
|---|---|---|
| Test 1 | New Data ID | UNIQUE |
| Test 2 | Existing ID with matching details | DUPLICATE |
| Test 3 | Existing ID with different details | FALSE POSITIVE |
| Test 4 | Missing required field | ERROR |
| Test 5 | Invalid request format | ERROR |

### Expected Behaviour

- UNIQUE: A new record is stored in DynamoDB.
- DUPLICATE: The existing record remains unchanged.
- FALSE POSITIVE: The existing record remains unchanged; different submitted details are reported.
- ERROR: The request is rejected or a processing error is returned.

---

## 10. Security and Access Management

The project uses AWS IAM to provide Lambda with permission to interact with DynamoDB.

Recommended production improvements:

- Replace broad DynamoDB permissions with table-specific IAM permissions.
- Enable appropriate API Gateway CORS settings for the website's origin.
- Validate and sanitize user input.
- Avoid exposing AWS credentials in frontend code.
- Enable monitoring through Amazon CloudWatch Logs.
- Use appropriate authentication and access controls before handling real personal data.

---

## 11. Project Limitations

The current implementation checks for duplicates using the same `dataId`.

It does not perform fuzzy matching, similarity scoring, or duplicate detection across different Data IDs.

A FALSE POSITIVE in this project specifically means that the Data ID already exists, but the submitted name, email, or city does not fully match the stored record.

The current application also does not save the differing submission for later review.

These features can be considered for future development.

---

## 12. Future Enhancements

- Add fuzzy matching for similar names and email addresses.
- Detect duplicate records across different Data IDs.
- Add an administrative dashboard.
- Maintain a record audit history.
- Add authentication and user management.
- Generate data validation reports.
- Add CloudWatch monitoring and alerts.
- Improve input validation and error handling.

---

## 13. Learning Outcomes

Through this project, I gained practical experience with:

- Building a serverless application using AWS.
- Creating and configuring an API Gateway HTTP API.
- Developing Python-based AWS Lambda functions.
- Connecting Lambda with Amazon DynamoDB.
- Designing a NoSQL database table.
- Implementing record validation and comparison logic.
- Integrating a frontend website with a cloud API.
- Understanding IAM permissions and API request-response flow.
- Testing different data validation scenarios.

---

## 14. Repository Structure

```text
ClearRecord/
│
├── index.html
│
├── README.md
│
└── architecture.png
```

---

## 15. Conclusion

ClearRecord demonstrates how AWS serverless services can be integrated to build a practical data validation application.

By combining Amazon API Gateway, AWS Lambda, Python, and Amazon DynamoDB, the system can process submitted records and classify them as UNIQUE, DUPLICATE, or FALSE POSITIVE.

This project provided hands-on experience in cloud application development, serverless computing, API integration, database operations, and backend validation.

**Project Name:** ClearRecord – Data Redundancy Removal System  
**Cloud Platform:** Amazon Web Services (AWS)  
**Category:** Cloud Computing | Serverless Application | Data Validation
