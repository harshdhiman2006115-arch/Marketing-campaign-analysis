Dashboard Report: Marketing Campaign Performance
Prepared by: Harsh
1. Purpose
The dashboard brings campaign results into one place so that channels, campaign types and audiences can be compared without going through the raw file. It is a Streamlit application written in Python, using pandas for calculations, Plotly for charts and SQLite for the monthly report.
The data is synthetic and covers 2021. The dashboard removes duplicate rows by default, leaving 1,27,465 campaigns.
2. Filters
The user can filter by campaign type, location and company, and switch duplicate removal on or off. The KPI cards, charts and reports update with each selection.
3. Key performance indicators
KPI	Value	Meaning
Total acquisition cost	$1,593.2M	Total spend on campaigns
Average ROI	5.00x	Average return recorded per campaign
Average conversion rate	8.02%	Share of clicks that convert
Clicks	70.19M	Total clicks received
Click-through rate	10.02%	Clicks divided by impressions
Average engagement score	5.48 / 10	Level of customer interaction
4. Visuals and why they are used
Visual	What it shows	Why this chart
Bar and line chart	Cost and average ROI by channel	Compares spend and return together
Trend chart	Monthly engagement and clicks	Shows changes over time
Horizontal bar chart	Conversion rate by channel	Makes ranking easy to read
Detail table	Top 100 campaigns by ROI	Lets the user inspect individual rows
Funnel	Impressions, clicks and estimated conversions	Shows the drop at each stage
Heatmap	Conversion by channel and location	Compares two dimensions at once
Segment bar chart	ROI by customer segment	Compares customer groups
5. Findings
Channels
Channel	Average ROI	Conversion rate
Email	5.01x	8.00%
Facebook	5.00x	8.04%
YouTube	5.00x	8.02%
Instagram	5.00x	8.02%
Website	4.99x	8.02%
Google Ads	4.99x	8.01%
Email has the highest ROI and Facebook the highest conversion rate, but the gaps are too small to matter. No channel clearly performs better than the others.
Campaigns and audiences
Influencer campaigns have the highest average ROI (5.01x) and Email campaigns the lowest (4.98x). By audience, the 35-44 group has the highest ROI and conversion rate, while 18-24 has the highest engagement. Again, the differences are very small.
Engagement over time
Monthly engagement stays between 5.43 and 5.51. There is no clear rise, fall or seasonal pattern.
Sales funnel
About 700.5M impressions led to 70.2M clicks and an estimated 5.63M conversions. The largest drop is between seeing an advertisement and clicking it. The estimated cost per conversion is about $283.
6. Recommendations
1.	Do not move budget between channels based on these averages alone, because the differences are too small.
2.	A/B test advertisement text and visuals to raise the click-through rate, since this is where most people drop off.
3.	Test landing pages to improve the conversion rate.
4.	Track cost per conversion for each campaign and review the most expensive ones.
5.	Collect revenue and actual conversion figures so that ROI can be verified.
7. Reports produced
The dashboard provides three downloads: a monthly analytics report, a marketing summary by campaign type and channel, and a top 100 campaign report.
8. Limitations
•	The data is synthetic, so the findings do not describe a real market.
•	Conversions are estimated as clicks multiplied by conversion rate.
•	There is no revenue, customer reach or website traffic column.
•	A few rows still have impossible click values from the cleaning stage.
•	The data is a fixed file and does not update automatically.
9. Conclusion
The dashboard covers campaign performance, channel comparison, engagement trends, conversion insights and reporting. Its main finding is that performance is very even across this dataset. With real campaign data, the same layout would help show where the actual differences are.

###   Data Cleaning Report: Marketing Campaign Dataset  ###
Prepared by: Harsh
1. Introduction
I worked with a marketing campaign dataset of 1,30,000 rows and 16 columns. It is synthetic practice data covering campaigns from 2021: company, campaign type, audience, channel, cost, ROI, clicks, impressions, engagement and date.
The data was not ready for analysis. It had blank cells, inconsistent spelling, numbers stored as text and values that are not possible. I cleaned it in a Jupyter notebook with Python and pandas so that the dashboard would be built on consistent figures.
2. Problems I found
•	Blank values: 48,756 empty cells across 15 columns, about 2.5% of each. Only the serial number was complete.
•	Inconsistent text: extra spaces and mixed capital letters. For example, the 6 real channels appeared as 36 different labels, and the 5 companies as 30.
•	Numbers stored as text: Duration included the word “days”, and Acquisition Cost had $ signs and commas.
•	Mixed date formats: dates were written in more than one style.
•	Invalid values: conversion rates outside 0 to 1, engagement scores outside 1 to 10, ROI far above the normal range, and clicks that were negative or higher than impressions.
3. My approach and why I chose it
I chose a method for each column based on the type of data it holds, instead of applying one rule to everything.
Column	What I did	Why
Company, Campaign Type, Channel, Location, Language, Customer Segment, Target Audience	Standardised spaces and capitals, then filled with the mode	These are categories, so an average has no meaning
Duration	Extracted the number, then filled with the mode	Only four values exist: 15, 30, 45 and 60 days
Conversion Rate	Removed invalid values, then filled with the mean	Valid values sit in a narrow range
Acquisition Cost	Removed $ and commas, then filled with the median	The median is a safe choice for money values
ROI	Treated values above 8 as invalid, then filled with the mean	Removing the outliers first keeps them out of the average
Engagement Score	Removed values outside 1 to 10, then filled with the median	It is a rating, so the middle value suits it
Clicks	Removed impossible values, then filled with the mean	A click count cannot be negative or exceed impressions
Impressions	Filled with the median	The median is not pulled by extreme values
Date	Converted to one format, then filled with randomly picked existing dates	This avoids piling thousands of rows onto a single day
I kept the rows with blanks instead of deleting them. The blanks were spread over many columns, so dropping every incomplete row would have thrown away a large share of otherwise useful data.
4. Results after cleaning
Measure	Before	After
Empty cells	48,756	0
Channel labels	36	6
Company labels	30	5
Average ROI	6.09	5.00
Average conversion rate	8.76%	8.01%
Average engagement score	5.62	5.47
Average clicks	567	551
The biggest improvement is in ROI. Only about 500 extreme values had raised the average from around 5 to above 6. Anyone using the raw data would have believed campaigns were performing much better than they were.
Conversion rate was also overstated, because a few values were far above what is possible.
5. Benefits of cleaning
•	Accurate KPIs: averages are no longer distorted by impossible values.
•	Correct grouping: each channel and company now appears once in charts and filters.
•	Usable calculations: cost and duration are numbers, so they can be added and averaged.
•	Trend analysis: dates are in one format, so results can be grouped by month.
•	Dashboard ready: the same file can be used in Streamlit or Power BI without further fixes.
6. Limitations and next improvements
While reviewing the final file, I found points that still need attention.
•	Duplicates were not removed. 2,535 rows repeat another row apart from the serial number. The dashboard removes them, but the cleaning notebook should do this at the start.
•	A few invalid clicks remain. I cleaned Clicks before filling Impressions, so rows with blank impressions could not be checked. As a result, 3 rows still have more clicks than impressions. Filling Impressions first fixes this order.
•	Filled values are estimates. Mode filling makes the most common category slightly larger, and random dates are not the real campaign dates.
•	ROI limit: the cut-off of 8 suits this dataset and should be reviewed for new data.
7. Conclusion
Cleaning turned a file with gaps, mixed labels and impossible values into one that can be analysed with confidence, keeping the limitations above in mind. The main lesson for me is that the method should match the column, and that the result should be checked again after cleaning. A column with no blanks can still contain wrong values.

