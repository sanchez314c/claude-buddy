# COMPLETE BUSINESS BUILDER PROMPT — Claude Code

> **Usage:** This skill generates a full business document suite as individual files in a structured directory. Replace all `[BRACKETED]` placeholders with your specifics. Claude will generate 130+ professional business documents from idea to funded, operational, and scaling.

---

## THE PROMPT

I need you to build a COMPLETE business from the ground up. This is not a summary or overview — I need every single document, plan, model, and deliverable that a real business would need to go from idea to funded, operational, and scaling.

The business concept is:
- **Business Name:** [BUSINESS_NAME]
- **Industry/Sector:** [INDUSTRY]
- **Core Product or Service:** [WHAT_YOU_SELL]
- **Target Customer:** [WHO_BUYS_IT]
- **Geographic Focus:** [WHERE — city, region, national, global]
- **Founder Background:** [YOUR_RELEVANT_EXPERIENCE — 2-3 sentences]
- **Starting Capital Available:** [HOW_MUCH_YOU_HAVE_NOW]
- **Target Revenue (Year 1):** [GOAL]
- **Business Model Type:** [service, product, SaaS, marketplace, franchise, etc.]
- **Differentiator:** [WHAT_MAKES_YOU_DIFFERENT]

---

## CRITICAL INSTRUCTIONS

1. **Generate EVERY document as its own separate file** in a directory structure at `./[BUSINESS_NAME]_Business_Package/`. Every document should be a complete, standalone, professional deliverable — not a skeleton or outline.

2. **Be exhaustively comprehensive using your maximum context window — include EVERYTHING, omit NOTHING.** Every document should be fully fleshed out with real calculations, real market data where possible, specific strategies, and actionable detail. Do NOT produce placeholder sections that say "insert data here" — generate realistic projections, research the market, and fill everything in.

3. **Work through the phases in order.** Each phase builds on the previous one. Save each document to disk as you complete it so nothing is lost to context limits.

4. **Use actual numbers.** Financial projections should have real math. Market sizing should use real methodology (TAM/SAM/SOM). Pricing should be based on competitive analysis. Do not hand-wave with "TBD" or "varies."

5. **Write for multiple audiences.** Some documents are internal (operations manual), some are for investors (pitch deck content), some are for banks (loan applications), some are for partners. Maintain appropriate tone and depth for each.

6. **If you approach context limits**, save your progress, tell me what's been completed and what remains, and I'll start a new session.

---

## DIRECTORY STRUCTURE

Create this exact directory structure and populate every file:

```
[BUSINESS_NAME]_Business_Package/
│
├── 00_MASTER_INDEX.md                    # Table of contents linking to all documents
│
├── 01_Foundation/
│   ├── 01_Business_Concept_Overview.md
│   ├── 02_Mission_Vision_Values.md
│   ├── 03_Founder_Story_and_Why.md
│   ├── 04_Problem_Solution_Framework.md
│   ├── 05_Business_Model_Canvas.md
│   ├── 06_Value_Proposition_Canvas.md
│   ├── 07_SWOT_Analysis.md
│   ├── 08_Competitive_Landscape_Analysis.md
│   └── 09_Unique_Selling_Proposition.md
│
├── 02_Market_Research/
│   ├── 01_Total_Addressable_Market_TAM.md
│   ├── 02_Serviceable_Addressable_Market_SAM.md
│   ├── 03_Serviceable_Obtainable_Market_SOM.md
│   ├── 04_Customer_Personas.md
│   ├── 05_Customer_Journey_Map.md
│   ├── 06_Market_Trends_and_Dynamics.md
│   ├── 07_Competitor_Deep_Dives.md
│   ├── 08_Pricing_Strategy_and_Analysis.md
│   ├── 09_Industry_Regulatory_Landscape.md
│   └── 10_Geographic_Market_Analysis.md
│
├── 03_Business_Plan/
│   ├── 01_Executive_Summary.md
│   ├── 02_Company_Description.md
│   ├── 03_Products_and_Services_Detail.md
│   ├── 04_Market_Analysis_Section.md
│   ├── 05_Organization_and_Management.md
│   ├── 06_Marketing_and_Sales_Strategy.md
│   ├── 07_Operational_Plan.md
│   ├── 08_Technology_and_Infrastructure.md
│   ├── 09_Financial_Plan_and_Projections.md
│   ├── 10_Funding_Request.md
│   ├── 11_Risk_Analysis_and_Mitigation.md
│   ├── 12_Implementation_Timeline.md
│   ├── 13_Exit_Strategy.md
│   └── 14_Appendices_and_Supporting_Data.md
│
├── 04_Financial_Package/
│   ├── 01_Startup_Cost_Breakdown.md
│   ├── 02_Revenue_Model_Detail.md
│   ├── 03_Pricing_Tiers_and_Packages.md
│   ├── 04_Monthly_Cashflow_Projection_Year1.md
│   ├── 05_Annual_PnL_Projection_Years1_5.md
│   ├── 06_Balance_Sheet_Projection_Years1_5.md
│   ├── 07_Break_Even_Analysis.md
│   ├── 08_Unit_Economics.md
│   ├── 09_Key_Financial_Metrics_and_KPIs.md
│   ├── 10_Sensitivity_Analysis.md
│   ├── 11_Capital_Requirements_Schedule.md
│   ├── 12_Use_of_Funds_Detail.md
│   ├── 13_Financial_Assumptions_Document.md
│   └── 14_Scenario_Planning_Best_Base_Worst.md
│
├── 05_Capital_Strategy/
│   ├── 01_Funding_Strategy_Overview.md
│   ├── 02_Bootstrapping_Phase_Plan.md
│   ├── 03_Friends_and_Family_Round.md
│   ├── 04_Angel_Investor_Package.md
│   ├── 05_Seed_Round_Strategy.md
│   ├── 06_Series_A_Readiness_Checklist.md
│   ├── 07_Bank_Loan_Application_Package.md
│   ├── 08_SBA_Loan_Considerations.md
│   ├── 09_Grant_Opportunities_Research.md
│   ├── 10_Revenue_Based_Financing_Options.md
│   ├── 11_Cap_Table_Model.md
│   ├── 12_Valuation_Methodology.md
│   ├── 13_Term_Sheet_Template.md
│   └── 14_Investor_FAQ_Document.md
│
├── 06_Brand_Identity/
│   ├── 01_Brand_Strategy_Document.md
│   ├── 02_Brand_Positioning_Statement.md
│   ├── 03_Brand_Personality_and_Voice.md
│   ├── 04_Visual_Identity_Brief.md
│   ├── 05_Logo_Design_Brief.md
│   ├── 06_Color_Palette_and_Typography.md
│   ├── 07_Brand_Messaging_Framework.md
│   ├── 08_Tagline_and_Slogans.md
│   ├── 09_Brand_Story_Narrative.md
│   ├── 10_Brand_Guidelines_Document.md
│   ├── 11_Tone_of_Voice_Guide.md
│   └── 12_Brand_Architecture.md
│
├── 07_Marketing_Plan/
│   ├── 01_Marketing_Strategy_Overview.md
│   ├── 02_Go_To_Market_GTM_Plan.md
│   ├── 03_Content_Marketing_Strategy.md
│   ├── 04_Social_Media_Strategy.md
│   ├── 05_SEO_Strategy.md
│   ├── 06_Paid_Advertising_Plan.md
│   ├── 07_Email_Marketing_Strategy.md
│   ├── 08_PR_and_Media_Relations_Plan.md
│   ├── 09_Partnership_and_Channel_Strategy.md
│   ├── 10_Referral_and_Loyalty_Program.md
│   ├── 11_Marketing_Budget_Allocation.md
│   ├── 12_Marketing_Calendar_Year1.md
│   ├── 13_Customer_Acquisition_Cost_Model.md
│   ├── 14_Conversion_Funnel_Design.md
│   └── 15_Launch_Campaign_Plan.md
│
├── 08_Sales_Strategy/
│   ├── 01_Sales_Strategy_Overview.md
│   ├── 02_Sales_Process_and_Pipeline.md
│   ├── 03_Sales_Playbook.md
│   ├── 04_Objection_Handling_Guide.md
│   ├── 05_Proposal_and_Quote_Templates.md
│   ├── 06_CRM_Setup_and_Workflow.md
│   ├── 07_Sales_Compensation_Plan.md
│   ├── 08_Territory_and_Account_Strategy.md
│   ├── 09_Sales_Forecasting_Model.md
│   └── 10_Key_Accounts_Strategy.md
│
├── 09_Operations/
│   ├── 01_Operations_Manual.md
│   ├── 02_Standard_Operating_Procedures.md
│   ├── 03_Supply_Chain_and_Vendor_Management.md
│   ├── 04_Quality_Control_Framework.md
│   ├── 05_Technology_Stack_and_Infrastructure.md
│   ├── 06_Tools_and_Software_Inventory.md
│   ├── 07_Workflow_and_Process_Maps.md
│   ├── 08_Facilities_and_Equipment_Plan.md
│   ├── 09_Inventory_Management_System.md
│   └── 10_Business_Continuity_Plan.md
│
├── 10_Legal_and_Compliance/
│   ├── 01_Entity_Structure_Recommendation.md
│   ├── 02_Formation_Checklist.md
│   ├── 03_Licensing_and_Permits_Checklist.md
│   ├── 04_Insurance_Requirements.md
│   ├── 05_Intellectual_Property_Strategy.md
│   ├── 06_Terms_of_Service_Template.md
│   ├── 07_Privacy_Policy_Template.md
│   ├── 08_Contract_Templates_Overview.md
│   ├── 09_Employment_Law_Considerations.md
│   ├── 10_Tax_Strategy_Overview.md
│   ├── 11_Regulatory_Compliance_Checklist.md
│   └── 12_Risk_and_Liability_Assessment.md
│
├── 11_People_and_Culture/
│   ├── 01_Organizational_Chart.md
│   ├── 02_Hiring_Plan_Year1_3.md
│   ├── 03_Job_Descriptions.md
│   ├── 04_Compensation_and_Benefits_Framework.md
│   ├── 05_Company_Culture_Document.md
│   ├── 06_Employee_Handbook_Outline.md
│   ├── 07_Onboarding_Process.md
│   ├── 08_Performance_Review_Framework.md
│   ├── 09_Equity_and_Option_Pool_Plan.md
│   └── 10_Advisory_Board_Strategy.md
│
├── 12_Growth_and_Scale/
│   ├── 01_Growth_Strategy_Overview.md
│   ├── 02_Phase_1_Launch_Plan_Months_1_6.md
│   ├── 03_Phase_2_Traction_Plan_Months_7_18.md
│   ├── 04_Phase_3_Scale_Plan_Months_19_36.md
│   ├── 05_Phase_4_Expansion_Plan_Years_3_5.md
│   ├── 06_Geographic_Expansion_Strategy.md
│   ├── 07_Product_Line_Expansion_Roadmap.md
│   ├── 08_Strategic_Partnerships_Pipeline.md
│   ├── 09_MA_Opportunity_Assessment.md
│   ├── 10_Franchise_or_License_Model.md
│   ├── 11_International_Expansion_Considerations.md
│   └── 12_Long_Term_Vision_5_10_Year.md
│
├── 13_Investor_Materials/
│   ├── 01_Pitch_Deck_Content.md
│   ├── 02_Executive_Summary_One_Pager.md
│   ├── 03_Investor_Data_Room_Checklist.md
│   ├── 04_Financial_Model_Summary.md
│   ├── 05_Traction_Metrics_Dashboard.md
│   ├── 06_Competitive_Moat_Analysis.md
│   ├── 07_Team_Bios_and_Credentials.md
│   ├── 08_Use_of_Funds_Narrative.md
│   ├── 09_Investor_Update_Template.md
│   └── 10_Due_Diligence_Preparation.md
│
├── 14_Customer_Experience/
│   ├── 01_Customer_Experience_Strategy.md
│   ├── 02_Customer_Onboarding_Flow.md
│   ├── 03_Support_Playbook.md
│   ├── 04_Feedback_and_NPS_System.md
│   ├── 05_Retention_Strategy.md
│   ├── 06_Upsell_Cross_Sell_Strategy.md
│   ├── 07_Community_Building_Plan.md
│   └── 08_Customer_Success_Metrics.md
│
├── 15_Metrics_and_Reporting/
│   ├── 01_KPI_Dashboard_Design.md
│   ├── 02_North_Star_Metric_Definition.md
│   ├── 03_Weekly_Reporting_Template.md
│   ├── 04_Monthly_Board_Report_Template.md
│   ├── 05_OKR_Framework.md
│   ├── 06_Financial_Reporting_Cadence.md
│   └── 07_Analytics_and_Attribution_Setup.md
│
└── 16_Launch_Checklist/
    ├── 01_Pre_Launch_Checklist.md
    ├── 02_Launch_Day_Runbook.md
    ├── 03_Post_Launch_30_60_90_Day_Plan.md
    ├── 04_Contingency_Plans.md
    └── 05_Success_Criteria_and_Go_No_Go.md
```

---

## DOCUMENT GENERATION RULES

### For Every Document:
- **Professional header** with document title, version, date, and confidentiality notice
- **Table of contents** for any document longer than 3 sections
- **Specific, actionable content** — no filler paragraphs or generic advice
- **Real numbers** — dollar amounts, percentages, timeframes, headcounts
- **Cross-references** to related documents in the package (e.g., "See 04_Financial_Package/08_Unit_Economics.md for detailed margin analysis")
- **Action items** where applicable — who does what by when

### For Financial Documents:
- Use consistent assumptions documented in `04_Financial_Package/13_Financial_Assumptions_Document.md`
- All projections must tie back to the revenue model
- Include formulas and methodology, not just final numbers
- Present tables in clean markdown format
- Monthly granularity for Year 1, quarterly for Years 2-3, annual for Years 4-5
- Every financial document must include a "Key Assumptions" section and a "Risks to This Projection" section

### For Strategic Documents:
- Include specific tactics, not just strategy labels
- Name real tools, platforms, and channels — not generic categories
- Include budgets or resource requirements for every strategy
- Define success metrics for every initiative
- Include timelines with milestones

### For Legal Documents:
- Include appropriate disclaimers that these are templates/starting points and should be reviewed by an attorney
- Be jurisdiction-aware based on the geographic focus provided
- Reference specific regulations, filing requirements, and deadlines where applicable

---

## EXECUTION INSTRUCTIONS

1. **Start with 00_MASTER_INDEX.md** — create the directory structure and master index first.

2. **Work through directories in numerical order.** Complete all files in a directory before moving to the next.

3. **Build forward references.** If a document in Section 03 needs data that will be detailed in Section 04, note the dependency and use preliminary figures, then verify consistency when you reach Section 04.

4. **After completing each directory**, state: "Completed [Directory Name] — [X] files generated. Moving to [Next Directory]."

5. **After all directories are complete**, do a final consistency pass:
   - Do all financial numbers tie together across documents?
   - Are there contradictions between strategy documents?
   - Do timelines align across the growth plan, hiring plan, and marketing calendar?
   - Does the use of funds match the capital requirements match the startup costs?

6. **Save a CONSISTENCY_CHECK.md** at the root documenting any cross-document alignment issues found and resolved.

7. **Total expected output: 130+ individual documents.** This is intentional. Do not consolidate or skip any.

---

## QUALITY GATES

Before considering any document "complete," verify it passes these checks:

- [ ] Contains specific numbers, dates, or metrics (not just qualitative statements)
- [ ] Actionable by someone who has never seen the rest of the package
- [ ] Cross-references related documents where appropriate
- [ ] Formatted consistently with other documents in the package
- [ ] Would not embarrass you if shown to a sophisticated investor or banker
- [ ] Contains no placeholder text, "TBD," or "insert here" sections
- [ ] Has been saved to the correct file path in the directory structure

---

## CONTEXT MANAGEMENT

This is a massive deliverable. Here's how to handle context limits:

**After every 10 files completed:**
- Save a progress checkpoint to `./[BUSINESS_NAME]_Business_Package/PROGRESS.md`
- List all completed files with checkmarks
- List all remaining files
- Note any cross-document dependencies that need resolution later

**If you hit a context limit:**
- Save all current work to disk immediately
- Update PROGRESS.md with exactly where you stopped
- Tell me: "Context limit reached. Completed X/130+ files. Resume with: 'Continue building the [BUSINESS_NAME] business package. Read PROGRESS.md at [path] and continue from where you left off.'"

**For continuation sessions:**
```
Continue building the [BUSINESS_NAME] business package. The progress tracker is at
./[BUSINESS_NAME]_Business_Package/PROGRESS.md. Read it, then read the most recent
3-4 completed documents for context continuity, and resume generating from the next
incomplete file. Maintain the same quality, depth, formatting, and cross-referencing
standards established in the earlier documents.
```

BEGIN GENERATING THE COMPLETE BUSINESS PACKAGE NOW. START WITH THE DIRECTORY STRUCTURE AND MASTER INDEX.

---

## OPTIONAL ADD-ON MODULES

Append any of these to the main prompt if applicable to your business:

### For Service Businesses (Contractors, Consultants, Agencies)

ADDITIONAL MODULE — SERVICE BUSINESS:
Also generate these files in a new directory `17_Service_Delivery/`:
- 01_Service_Catalog_and_Descriptions.md
- 02_Service_Level_Agreements.md
- 03_Project_Management_Framework.md
- 04_Estimation_and_Quoting_Process.md
- 05_Subcontractor_Management.md
- 06_Client_Communication_Cadence.md
- 07_Portfolio_and_Case_Study_Templates.md
- 08_Warranty_and_Guarantee_Policies.md
- 09_Scheduling_and_Capacity_Planning.md
- 10_Materials_and_Procurement_Strategy.md

### For SaaS / Tech Products

ADDITIONAL MODULE — SAAS/TECH:
Also generate these files in a new directory `17_Product_Development/`:
- 01_Product_Requirements_Document.md
- 02_Technical_Architecture_Overview.md
- 03_MVP_Definition_and_Scope.md
- 04_Product_Roadmap_12_Month.md
- 05_Sprint_and_Release_Planning.md
- 06_API_Strategy.md
- 07_Data_Strategy_and_Architecture.md
- 08_Security_and_Compliance_Framework.md
- 09_DevOps_and_Infrastructure_Plan.md
- 10_Beta_Testing_Strategy.md
- 11_Feature_Prioritization_Framework.md
- 12_Technical_Debt_Management.md

### For Franchise Models

ADDITIONAL MODULE — FRANCHISE:
Also generate these files in a new directory `17_Franchise_Development/`:
- 01_Franchise_Model_Overview.md
- 02_Franchise_Disclosure_Document_Outline.md
- 03_Franchise_Operations_Manual.md
- 04_Franchisee_Selection_Criteria.md
- 05_Territory_Mapping_and_Rights.md
- 06_Franchise_Fee_Structure.md
- 07_Training_Program_Design.md
- 08_Franchisee_Support_System.md
- 09_Quality_and_Brand_Compliance.md
- 10_Franchise_Growth_Projections.md

### For Marketplace / Platform Businesses

ADDITIONAL MODULE — MARKETPLACE:
Also generate these files in a new directory `17_Platform_Strategy/`:
- 01_Platform_Economics_Model.md
- 02_Supply_Side_Acquisition_Strategy.md
- 03_Demand_Side_Acquisition_Strategy.md
- 04_Chicken_and_Egg_Launch_Strategy.md
- 05_Trust_and_Safety_Framework.md
- 06_Dispute_Resolution_Process.md
- 07_Platform_Governance_Policies.md
- 08_Network_Effects_Analysis.md
- 09_Take_Rate_and_Monetization_Model.md
- 10_Platform_Technology_Requirements.md

### For E-Commerce / Physical Products

ADDITIONAL MODULE — ECOMMERCE/PRODUCT:
Also generate these files in a new directory `17_Product_and_Fulfillment/`:
- 01_Product_Sourcing_Strategy.md
- 02_Manufacturing_and_Production_Plan.md
- 03_Fulfillment_and_Logistics.md
- 04_Returns_and_Exchange_Policy.md
- 05_Packaging_and_Unboxing_Experience.md
- 06_Inventory_Forecasting_Model.md
- 07_Marketplace_Channel_Strategy.md
- 08_DTC_vs_Wholesale_Analysis.md
- 09_Product_Photography_and_Content_Guide.md
- 10_SKU_Management_Framework.md

## Optional Arguments

$ARGUMENTS

If the user provides arguments after `/newidea`, treat them as the business concept description and use them to pre-fill the bracketed placeholders where possible. For example:

`/newidea AI-powered pet food delivery SaaS for urban millennials` would pre-populate:
- Business Name: derived from concept
- Industry: Pet Food / E-Commerce
- Core Product: AI-powered pet food delivery
- Target Customer: Urban millennials
- Business Model Type: SaaS

Any fields that cannot be inferred from the arguments should still use the `[BRACKETED]` placeholder format and the user should be prompted to fill them in before generation begins.
