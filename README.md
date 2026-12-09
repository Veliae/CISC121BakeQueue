
# BakeQueue: Bakery Order Organizer

## Project Overview

BakeQueue is a Python application that helps bakeries organize customer orders based on their required preparation start times. Instead of organizing orders only by pickup time, the application also considers how long each bakery item takes to prepare.

The application uses Merge Sort to arrange orders from the earliest required preparation time to the latest. It also provides an interactive graphical interface using Gradio, allowing users to visualize each step of the sorting process.

## Problem Statement

Bakeries often receive multiple customer orders with different pickup times and preparation durations. Organizing orders manually can be time-consuming and may cause orders to be prepared late.

BakeQueue solves this problem by calculating the required preparation start time for each order and sorting the orders into a preparation queue.

Required Start Time = Pickup Time - Preparation Duration

## Computational Thinking

### 1. Decomposition

The problem is divided into smaller tasks:

- Collect customer order information.
- Validate the user's input.
- Convert pickup times into minutes.
- Calculate required preparation start times.
- Sort orders using Merge Sort.
- Display the sorting process and final results.

### 2. Pattern Recognition

Every bakery order contains similar information, including the bakery item, pickup time and preparation duration.

All orders can be compared using their calculated preparation start times. This common pattern allows the same sorting algorithm to be applied to every order.

### 3. Abstraction

The application focuses only on information necessary for organizing bakery orders:

- Order ID
- Bakery item
- Pickup time
- Preparation duration
- Required preparation start time

Other information, such as customer names, prices and payment methods, is excluded because it is not necessary for the sorting process.

### 4. Algorithm Design

The application uses Merge Sort to organize bakery orders.

1. Calculate the required start time for each order.
2. Divide the order list into two halves.
3. Recursively divide each half until each group contains one or zero orders.
4. Compare the preparation start times.
5. Merge the groups in ascending order.
6. Continue merging until all orders are sorted.
7. Display the final preparation queue.

## Why Merge Sort?

Merge Sort was selected because it efficiently organizes large lists and has a time complexity of O(n log n).

Merge Sort is also stable in this implementation. When two orders have identical preparation start times, their original relative order is preserved.

The sorting algorithm was implemented manually without using Python's built-in sorted() or sort() functions.

## Algorithm Flowchart

```mermaid
flowchart TD
    A([Start]) --> B[Enter bakery order]
    B --> C{Valid input?}
    C -->|No| D[Display error message]
    D --> B
    C -->|Yes| E[Calculate preparation start time]
    E --> F[Add order to list]
    F --> G{More orders?}
    G -->|Yes| B
    G -->|No| H[Start Merge Sort]
    H --> I{List size <= 1?}
    I -->|Yes| J[Return list]
    I -->|No| K[Divide into two halves]
    K --> L[Recursively sort both halves]
    L --> M[Compare and merge orders]
    M --> J
    J --> N[Display sorting visualization]
    N --> O[Display final preparation queue]
    O --> P([End])
```

## Data Representation

Each bakery order is stored as a Python dictionary containing its ID, item, pickup time, preparation duration and calculated start time.

Multiple orders are stored in a list.

Pickup times are converted into total minutes to make numerical comparisons easier.

## Assumptions and Limitations

- All orders are scheduled within the same day.
- Pickup times use the 24-hour HH:MM format.
- Preparation durations must be positive whole numbers.
- Preparation cannot begin on the previous day.
- Orders with identical start times maintain their original relative order.
- The application organizes preparation priorities but does not account for oven capacity, employee availability or overlapping preparation tasks.

## Graphical User Interface

The application uses Gradio to provide an interactive interface.

Users can:

- Add bakery orders.
- Load sample orders.
- Clear existing orders.
- Start Merge Sort.
- Navigate through sorting steps.
- View the final preparation queue.

The visualization uses different colours to represent the sorting process:

- Cream: Left group
- Pink: Right group
- Yellow: Orders being compared
- Green: Merged result

## Testing and Verification

| Test Case | Input | Expected Result | Actual Result |
|---|---|---|---|
| Normal sorting | Four sample orders | Croissants, Chocolate Cake, Cookies, Cupcakes | Verify |
| Equal start times | Cookies and Cupcakes | Original relative order preserved | Verify |
| Empty list | No orders | Error message | Verify |
| Single order | Brownies, 15:00, 60 minutes | Brownies at 2:00 PM | Verify |
| Invalid pickup time | 25:00 | Error message | Verify |
| Negative duration | -30 minutes | Error message | Verify |
| Missing item | Blank item name | Error message | Verify |
| Previous-day preparation | 01:00, 120 minutes | Error message | Verify |
| Incorrect time format | abc | Error message | Verify |
| Decimal duration | 30.5 minutes | Error message | Verify |

## Application Screenshots

### Main Interface

![Main Interface](screenshots/01_interface.png)

### Splitting the Orders

![Split Step](screenshots/02_split.png)

### Comparing Orders

![Comparison Step](screenshots/03_comparison.png)

### Final Sorted Queue

![Final Queue](screenshots/04_final_queue.png)

### Invalid Input Handling

![Invalid Input](screenshots/05_invalid_input.png)

### Single Order Test

![Single Order](screenshots/06_single_order.png)

## Installation and Setup

Requirements:

- Python 3
- Gradio

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python app.py
```

Open the local URL displayed in the terminal.

## Live Application

Render deployment: https://cisc121bakequeue.onrender.com/

## Technologies Used

- Python
- Gradio
- HTML and CSS
- Visual Studio Code
- GitHub
- Render

## Author

Name: Vicky Wang

Course: CISC 121 - Introduction to Computing

## AI Acknowledgment

ChatGPT was used to assist with brainstorming, refining Python code, debugging, and preparing project documentation. The application was written, reviewed, tested and implemented by the student.
