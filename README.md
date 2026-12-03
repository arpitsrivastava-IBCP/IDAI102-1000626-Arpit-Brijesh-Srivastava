# ShopImpact — Conscious Shopping Dashboard

**Track Smarter. Shop Responsibly. Make an Impact.**

ShopImpact is an interactive web application developed using Python and Streamlit to promote responsible consumption and sustainable shopping. It helps users track purchases, calculate estimated carbon footprints, analyse spending patterns, and explore environmentally conscious alternatives.

## Live Application

**Launch ShopImpact:**  
https://shopimpact-vis.streamlit.app/

## GitHub Repository

https://github.com/arpitsrivastava-IBCP/IDAI102-1000626-Arpit-Brijesh-Srivastava

## Academic Information

| Particulars | Details |
|---|---|
| Student Name | Arpit Brijesh Srivastava |
| Candidate Registration Number | 1000626 |
| School | Viraj International School |
| Career-related Study | Artificial Intelligence |
| Course | Python Programming |
| Course Code | IDAI102 |
| Assessment | Summative Assessment (SA) |

## Project Overview

Every purchase has an environmental impact. However, consumers may not always consider the environmental consequences of their shopping decisions.

ShopImpact addresses this problem by allowing users to record purchases, estimate their carbon footprint, monitor monthly spending, and discover more sustainable alternatives.

The project demonstrates how Python programming and interactive data visualisation can be used to encourage responsible consumer behaviour.

## Project Objectives

- Promote environmental awareness and responsible consumption.
- Track personal purchases and spending patterns.
- Estimate the environmental impact of purchases.
- Recommend sustainable shopping alternatives.
- Demonstrate practical applications of Python programming.

## Key Features

### 1. Purchase Tracking

- Record product names, brands, categories, prices, and purchase dates.
- Validate purchase information before recording it.
- Allow intentional repeat purchases.
- Edit or delete previously recorded purchases.

### 2. Carbon Footprint Calculator

- Calculate estimated CO₂ equivalent emissions using category-specific multipliers.
- Display the estimated environmental impact of individual purchases.
- Monitor the overall carbon footprint through the dashboard.

### 3. Live Monthly Dashboard

- Monitor total monthly spending.
- View estimated monthly CO₂ emissions.
- Calculate average item price and average carbon impact per item.
- Filter purchase records by year and month.
- Explore spending and carbon impact through interactive charts.

### 4. Greener Alternatives

Provides category-specific suggestions that encourage sustainable shopping decisions, including:

- Repairing and reusing existing products.
- Choosing durable products.
- Exploring second-hand and vintage alternatives.

### 5. Eco Badges and Achievements

Users can unlock sustainability achievements by meeting specific purchasing requirements.

The application includes:

- Conscious Starter
- Eco Saver
- Low Impact Shopper
- Circular Champion
- Mindful Explorer

Each achievement has its own conditions and tracks the user's progress.

### 6. Python Turtle Graphics

The application includes a Python Turtle Graphics eco-leaf artwork feature linked to the Eco Saver achievement. The artwork becomes available after the required qualifying purchases are recorded.

### 7. Data Management and Accessibility

- Download monthly purchase reports in CSV format.
- Download purchase records as a JSON backup.
- Restore purchase records using a JSON backup file.
- Edit or delete recorded purchases.
- Enable High Contrast Mode for improved accessibility.

## Application Screenshots

### 1. Main Dashboard and Purchase Form

The main interface provides access to purchase recording, sustainability tips, and the monthly dashboard.

![ShopImpact Main Dashboard](screenshots/01-dashboard.webp.png)

### 2. Recording a Purchase

Users can enter purchase details and receive confirmation along with the estimated carbon impact.

![Purchase Recorded](screenshots/02-purchase-recorded.webp.png)

### 3. Greener Alternatives and Monthly Analytics

The application displays sustainable alternatives alongside monthly spending and carbon footprint visualisations.

![Monthly Dashboard](screenshots/03-monthly-dashboard.webp.png)

### 4. Eco Badges and Turtle Graphics

Users can view achievement requirements and track their progress towards unlocking sustainability rewards.

![Eco Badges and Turtle Graphics](screenshots/04-badges-and-turtle.webp.png)

### 5. Data Management and Accessibility

Users can manage recorded purchases, export reports, and enable High Contrast Mode.

![Data Management and Accessibility](screenshots/05-data-management.webp.png)

## Carbon Footprint Calculation

The application uses the following formula:

**Estimated CO₂e Impact = Purchase Price × Category Multiplier**

| Product Category | Multiplier (kg CO₂e/₹) |
|---|---:|
| Electronics | 0.025 |
| Leather Footwear | 0.020 |
| New Clothing | 0.015 |
| Reusable Household Items | 0.005 |
| Second-hand Clothing | 0.002 |

These multipliers are illustrative educational assumptions and do not represent scientifically verified product-level emissions.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming and application logic |
| Streamlit | Interactive web interface |
| Matplotlib | Data visualisation |
| Python Turtle | Custom reward graphics |
| JSON and CSV | Data management and export |
| HTML and CSS | Interface styling |
| Unittest and AppTest | Automated testing |
| GitHub | Source code management |
| Streamlit Community Cloud | Application deployment |

## Python Programming Concepts

The project demonstrates the practical implementation of:

- Variables and data types
- Lists and dictionaries
- Conditional statements and loops
- Functions and modular programming
- Exception handling and input validation
- File handling
- Date and time operations
- Turtle graphics
- Automated software testing

## Installation and Execution

Follow these steps to run ShopImpact locally.

**1. Clone the repository**

```bash
git clone https://github.com/arpitsrivastava-IBCP/IDAI102-1000626-Arpit-Brijesh-Srivastava.git
```

**2. Open the project folder**

```bash
cd IDAI102-1000626-Arpit-Brijesh-Srivastava
```

**3. Install the required dependencies**

```bash
python -m pip install -r requirements.txt
```

**4. Run the Streamlit application**

```bash
python -m streamlit run shopimpact.py
```

The application will open in your browser.

## Project Structure

```text
IDAI102-1000626-Arpit-Brijesh-Srivastava/
│
├── shopimpact.py
├── requirements.txt
├── README.md
│
└── screenshots/
    ├── 01-dashboard.webp
    ├── 02-purchase-recorded.webp
    ├── 03-monthly-dashboard.webp
    ├── 04-badges-and-turtle.webp
    └── 05-data-management.webp
```

## Testing and Validation

The application was tested for:

- Calculation accuracy
- Input validation
- Badge conditions
- Monthly filtering
- Data restoration
- CSV exports
- Graphical assets

**Automated test results: 9 out of 10 tests passed.**

The remaining interface test encountered a local Windows Application Control restriction affecting a Pandas dependency. Further interface verification is required in a compatible environment.

## Data Storage and Privacy

ShopImpact uses Streamlit session state to maintain purchase records during an active application session.

Records are not guaranteed to remain permanently available after a session ends or the browser is restarted. Users can download a JSON backup and restore their records later using the application's restore feature.

## Limitations and Future Scope

- Carbon footprint calculations are estimates and may differ from actual product emissions.
- Purchase records use session-based storage rather than a permanent database.
- Users should download JSON backups to preserve their records.
- Future improvements may include permanent database integration, scientifically sourced carbon footprint datasets, personalised recommendations, and AI-powered sustainability insights.

## Sustainability and Social Impact

ShopImpact aligns conceptually with the following United Nations Sustainable Development Goals:

- **SDG 12 — Responsible Consumption and Production**
- **SDG 13 — Climate Action**

The application encourages users to reflect on their purchasing decisions and adopt more environmentally responsible habits.

## Conclusion

ShopImpact demonstrates how Python programming can address real-world sustainability challenges through interactive dashboards, data visualisation, creative graphics, and rule-based recommendations.

By combining technical knowledge with environmental awareness, the project aims to encourage responsible consumer behaviour and more mindful shopping decisions.

---

**ShopImpact — Small Choices. Meaningful Impact.**

Developed as part of the IBCP Python Programming Summative Assessment at Viraj International School.
