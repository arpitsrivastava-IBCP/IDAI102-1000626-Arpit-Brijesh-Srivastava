# ShopImpact — Conscious Shopping Dashboard

**Track Smarter. Shop Responsibly. Make an Impact.**

ShopImpact is an interactive web application developed using Python and Streamlit to promote responsible consumption and sustainable shopping. It helps users track purchases, calculate estimated carbon footprints, analyse spending patterns and explore environmentally conscious alternatives.

## Live Application

[Launch ShopImpact](https://shopimpact-vis.streamlit.app/)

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

## Project Objectives

- Promote environmental awareness and responsible consumption.
- Track personal purchases and spending patterns.
- Estimate the environmental impact of purchases.
- Recommend sustainable shopping alternatives.
- Demonstrate practical applications of Python programming.

## Key Features

- **Purchase Tracking:** Record product names, brands, categories, prices and purchase dates.
- **Carbon Footprint Calculator:** Calculate estimated CO₂ emissions using category-specific multipliers.
- **Monthly Dashboard:** Monitor spending, estimated emissions and category-wise statistics through interactive charts.
- **Greener Alternatives:** Receive category-specific recommendations encouraging repair, reuse and responsible consumption.
- **Eco Badges:** Unlock sustainability achievements based on purchasing behaviour.
- **Python Turtle Graphics:** Earn custom Turtle-generated reward artwork by satisfying Eco Saver conditions.
- **Purchase Management:** Edit, delete and filter purchase records.
- **Backup and Restoration:** Export, import and merge purchase records using JSON.
- **CSV Export:** Download purchase history for further analysis.
- **Accessibility:** High-contrast mode, clear navigation and user-friendly validation messages.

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

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Launch the application:

```bash
python -m streamlit run shopimpact.py
```

Run automated tests:

```bash
python -m unittest discover -s tests -v
```

## Testing and Validation

The application was tested for calculation accuracy, input validation, badge conditions, monthly filtering, data restoration, CSV exports and graphical assets.

**Automated test results: 9 out of 10 tests passed.**

The remaining interface test encountered a local Windows Application Control restriction affecting a Pandas dependency. Further interface verification is required in a compatible environment.

## Sustainability and Social Impact

ShopImpact aligns conceptually with the United Nations Sustainable Development Goals:

- **SDG 12 — Responsible Consumption and Production**
- **SDG 13 — Climate Action**

The application encourages users to reflect on their purchasing decisions and adopt environmentally responsible habits.

## Limitations and Future Scope

The application uses educational carbon estimates and session-based data storage. Future improvements may include permanent database integration, scientifically sourced carbon footprint datasets, personalised recommendations and AI-powered sustainability insights.

## Conclusion

ShopImpact demonstrates how Python programming can address real-world sustainability challenges through interactive dashboards, data visualisation, creative graphics and rule-based recommendations. The project combines technical knowledge with environmental awareness to encourage responsible consumer behaviour.

---

**ShopImpact — Small Choices. Meaningful Impact.**

Developed as part of the IBCP Python Programming Summative Assessment at Viraj International School.
