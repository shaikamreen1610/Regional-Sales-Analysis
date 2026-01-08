# importing libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# importing data
sheets = pd.read_excel(r"C:\Users\DELL\Downloads\Regional Sales Dataset.xlsx", sheet_name=None)

# assign dataframes to each sheet
df_sales = sheets['Sales Orders']
df_customers = sheets['Customers']
df_products = sheets['Products']
df_regions = sheets['Regions']
df_state_reg = sheets['State Regions']
df_budgets = sheets['2017 Budgets']

# print(df_sales.head(5))
# print(df_customers.head(5))
# print(df_regions.head(5))
# print(df_state_reg.head(5))
# print(df_budgets.head(5))

# adjusted header 
new_header = df_state_reg.iloc[0]
df_state_reg.columns = new_header
df_state_reg = df_state_reg[1:].reset_index(drop = True)
# print(df_state_reg.head(5))


# data cleaning and preparing

# joined customer table
df= df_sales.merge(
    df_customers,
    how='left',
    left_on='Customer Name Index',
    right_on='Customer Index'
)
# print(df.head())

# joined product table
df= df.merge(
    df_products,
    how='left',
    left_on='Product Description Index',
    right_on='Index'
    )
# print(df.head())

# joined regions table
df= df.merge(
    df_regions,
    how='left',
    left_on='Delivery Region Index',
    right_on='id'
    )
# print(df.head(5))

# joined budgets table 
df = df.merge(
    df_budgets,
    how='left',
    on='Product Name'
)
# print(df.head())

# joined state_reg table 
df= df.merge(
    df_state_reg[['State Code','Region']], #only 2 columns from state_reg table
    how='left',
    left_on='state_code',
    right_on='State Code'
    )
# print(df.head(5))


# deleting repeated columns which are created while joining tables
# Customer Index
# Index
# id
# State Code

deleting_columns= ['Customer Index','Index','id','State Code']
df = df.drop(columns=deleting_columns,errors='ignore')

# print(df.head())


# print(df.columns.values) #checking columns

# df.to_csv('file.csv') #exporting file to check

#only necessary columns are keeping and other columns are deleting
columns_to_keep=[
    'OrderNumber',
    'OrderDate',
    'Customer Names',
    'Channel',
    'Product Name',
    'Order Quantity',
    'Unit Price',
    'Line Total',
    'Total Unit Cost',
    'state_code',
    'state',
    'county',
    'Region',
    'latitude',
    'longitude',
    '2017 Budgets'
]

df= df[columns_to_keep]
# print(df.head())


# Rename columns
df=df.rename(columns={
    'OrderNumber' : 'Order_Number',
    'OrderDate' :'Order_Date',
    'Customer Names': 'Customer_Names',
    'Product Name' :'Product_Name',
    'Order Quantity': 'Order_Quantity',
    'Unit Price':'Unit_Price',
    'Line Total' :'Revenvue',
    'Total Unit Cost': 'Total_Unit_Cost',
    '2017 Budgets':'Budget'
}) 

# print(df.head())

# blank out budget column which are non 2017 budgets
df.loc[df['Order_Date'].dt.year != 2017, 'Budget'] = pd.NA


# print(df[['Order_Date','Budget']].head())   
# print(df.loc[df['Order_Date'].dt.year == 2017,['Order_Date','Budget']])


# filtering the data set to include only 2017 year records
df_2017 = df[df['Order_Date'].dt.year == 2017]
# print(df_2017)


# feature Engineering
df['Total_cost'] = df['Order_Quantity'] * df['Total_Unit_Cost']

df['Profit'] = df['Revenvue'] -  df['Total_cost']
 
df['Profit_margin_percent'] = df['Profit'] / df['Revenvue'] * 100

# print(df.head(5))


# df.to_csv('file2.csv')
# --------------------------------------------------------------------

# EDA

# Montly sales revenue

# Ensure Order_Date is datetime
df['Order_Date'] = pd.to_datetime(df['Order_Date'])

# Create a "Month" column (year + month)
df['Month'] = df['Order_Date'].dt.to_period('M')

# Group by Month and calculate total Revenue
monthly_sales = df.groupby('Month')['Revenvue'].sum()

# Plot line chart
plt.figure(figsize=(12,6))
monthly_sales.plot(kind='line', marker='o')

# Chart styling
plt.title('Monthly Sales (Revenue)', fontsize=14)
plt.xlabel('Month', fontsize=12)
plt.ylabel('Total Revenue', fontsize=12)
plt.xticks(rotation=45)
plt.grid(True, linestyle='--', alpha=0.6)

# plt.show()


# ---------------------
# Overall Monthly Sales Trend (Excluding 2018)

df['order_month_name'] = df['Order_Date'].dt.month_name()
df['order_month_num'] = df['Order_Date'].dt.month



df_ = df[df['Order_Date'].dt.year != 2018]   # exclude any partial-year data (i.e., January and February of 2018) so that the monthly totals aren’t skewed by an incomplete year.
                                            #I create df_ so I don’t alter the original df, preserving it intact for other analyses while filtering just for this chart.

# Group by month number and month name, sum revenue, then sort by month number
monthly_sales = (
    df_.groupby(['order_month_num', 'order_month_name'])['Revenvue'].sum().sort_index()
)

# Plot setup
from matplotlib.ticker import FuncFormatter

plt.figure(figsize=(13, 4))
plt.plot(
    monthly_sales.index.get_level_values(1), 
    monthly_sales.values,                     
    marker='o',                                
    color='navy'                               
)

# Scale y-axis values to millions for readability
formatter = FuncFormatter(lambda x, pos: f'{x/1e6:.1f}M')
plt.gca().yaxis.set_major_formatter(formatter)

# Add title and axis labels
plt.title('Overall Monthly Sales Trend (Excluding 2018)')
plt.xlabel('Month')
plt.ylabel('Total Revenue (Millions)')

plt.xticks(rotation=45)
plt.tight_layout()

# plt.show()


# --------------------

# Top 10 Products by Revenue (in Millions)

# Calculate total revenue for each product and convert values to millions

top_prod = df.groupby('Product_Name')['Revenvue'].sum() / 1_000_000

# Select the top 10 products by revenue
top_prod = top_prod.nlargest(10)

# Set the figure size for clarity
plt.figure(figsize=(9, 4))

# Plot a horizontal bar chart: x-axis as revenue in millions, y-axis as product names
sns.barplot(
    x=top_prod.values,    
    y=top_prod.index,     
    palette='viridis'     
)

plt.title('Top 10 Products by Revenue (in Millions)')
plt.xlabel('Total Revenue (in Millions)')              
plt.ylabel('Product Name')                             

plt.tight_layout()

# plt.show()
# -----------------------------------------------------------------------------------

# Bottom 10 Products by Revenue (in Millions)
bottom_prod = df.groupby('Product_Name')['Revenvue'].sum() / 1_000_000

# Select the top 10 products by revenue
bottom_prod = bottom_prod.nsmallest(10)

# Set the figure size for clarity
plt.figure(figsize=(9, 4))

# Plot a horizontal bar chart: x-axis as revenue in millions, y-axis as product names
sns.barplot(
    x=bottom_prod.values,    
    y=bottom_prod.index,     
    palette='viridis'     
)

plt.title('Bottom 10 Products by Revenue (in Millions)')
plt.xlabel('Total Revenue (in Millions)')              
plt.ylabel('Product Name')                             

plt.tight_layout()

plt.show()
# ----------------------------------------------------------------------
#  Top 10 Products by avg profit margin

top_margin = (
    df.groupby('Product_Name')['Profit']
      .mean()                        # Calculate mean profit for each product
      .sort_values(ascending=False)  # Sort from highest to lowest average profit
      .head(10)                      # Keep only the top 10 products
)

plt.figure(figsize=(9, 4))

sns.barplot(
    x=top_margin.values,    # X-axis: average profit values
    y=top_margin.index,     # Y-axis: product names
    palette='viridis'       # Color palette for the bars
)

plt.title('Top 10 Products by Avg Profit Margin')  # Chart title
plt.xlabel('Average Profit Margin (USD)')          # X-axis label
plt.ylabel('Product Name')                         # Y-axis label
plt.tight_layout()
plt.show()
# -------------------------------------------------------------------
# 6. sales by channel
chan_sales= df.groupby('Channel') ['Revenvue'].sum().sort_values(ascending=True)
plt.figure(figsize=(5,5))
plt.pie(
    chan_sales.values,
    labels=chan_sales.index,
    autopct='%1.1f%%',
    colors=sns.color_palette('coolwarm')
)
plt.title('Total sales by channel')
plt.tight_layout()
plt.show()

# ----------------------------------------------------------------------
# 7.Average Order Value (AOV) Distribution

aov = df.groupby('Order_Number')['Revenvue'].sum()

plt.figure(figsize=(12, 4))

plt.hist(
    aov,               # Data: list of order values
    bins=50,           # Number of bins to group order values
    color='skyblue',   # Fill color of the bars
    edgecolor='black'  # Outline color of the bars
)

plt.title('Distribution of Average Order Value')
plt.xlabel('Order Value (USD)')
plt.ylabel('Number of Orders')

plt.tight_layout()

plt.show()
# ------------------------------------------------------------------
# 8. Unit Price Distribution per Product

plt.figure(figsize=(12,4))

sns.boxplot(
    data=df,
    x='Product_Name',   # X-axis: product categories
    y='Unit_Price',      # Y-axis: unit price values
    color='g'            # Box color
)

plt.title('Unit Price Distribution per Product')  # Chart title
plt.xlabel('Product')                              # X-axis label
plt.ylabel('Unit Price (USD)')                     # Y-axis label

plt.xticks(rotation=45, ha='right')

plt.tight_layout()

plt.show()
# ----------------------------------------------------------------------
# 9. Total Sales by US Region

region_sales = (
    df
    .groupby('Region')['Revenvue']
    .sum()
    .sort_values(ascending=False)  # so bars go top→bottom
    / 1e6                         # convert to millions
)

plt.figure(figsize=(10, 4))
sns.barplot(
    x=region_sales.values,
    y=region_sales.index,
    palette='Greens_r'          # dark→light green
)

plt.title('Total Sales by US Region', fontsize=16, pad=12)
plt.xlabel('Total Sales (in Millions USD)', fontsize=12)
plt.ylabel('US Region', fontsize=12)
plt.xticks(rotation=0)
sns.despine(left=True, bottom=True)

plt.tight_layout()
plt.show()

# -------------------------------------------------------------------------------
# 11. Top 10 customer by Revenue and Order Count

top_rev = (
    df.groupby('Customer_Names')['Revenvue']
      .sum()                        # Sum revenue for each customer
      .sort_values(ascending=False) # Sort from highest to lowest
      .head(10)                     # Keep top 10 customers
)

bottom_rev = (
    df.groupby('Customer_Names')['Revenvue']
      .sum()                        # Sum revenue for each customer
      .sort_values(ascending=True)  # Sort from lowest to highest
      .head(10)                     # Keep bottom 10 customers
)

fig, axes = plt.subplots(1, 2, figsize=(16, 5))

# Plot 1: Top 10 customers by revenue (converted to millions)
sns.barplot(
    x=top_rev.values / 1e6,    # X-axis: revenue in millions
    y=top_rev.index,           # Y-axis: customer names
    palette='Blues_r',         # Color palette (reversed blues)
    ax=axes[0]                 # Draw on the left subplot
)
axes[0].set_title('Top 10 Customers by Revenue', fontsize=14)         # Title
axes[0].set_xlabel('Revenue (Million USD)', fontsize=12)              # X-axis label
axes[0].set_ylabel('Customer Name', fontsize=12)                      # Y-axis label

# Plot 2: Bottom 10 customers by revenue (converted to millions)
sns.barplot(
    x=bottom_rev.values / 1e6, # X-axis: revenue in millions
    y=bottom_rev.index,        # Y-axis: customer names
    palette='Reds',            # Color palette (reds)
    ax=axes[1]                 # Draw on the right subplot
)
axes[1].set_title('Bottom 10 Customers by Revenue', fontsize=14)      # Title
axes[1].set_xlabel('Revenue (Million USD)', fontsize=12)              # X-axis label
axes[1].set_ylabel('Customer Name', fontsize=12)                      # Y-axis label

plt.tight_layout()
plt.show()
# -------------------------------------------------------
#  12. Average Profit Margin by Channel

channel_margin = (
    df.groupby('Channel')['Profit_margin_percent']  # Group by sales channel
      .mean()                                  # Calculate mean profit margin %
      .sort_values(ascending=False)            # Sort channels from highest to lowest margin
)

plt.figure(figsize=(6, 4))

ax = sns.barplot(
    x=channel_margin.index,    # X-axis: channel names
    y=channel_margin.values,   # Y-axis: average profit margin values
    palette='coolwarm'         # Color palette for bars
)
plt.title('Average Profit Margin by Channel')  # Main title
plt.xlabel('Sales Channel')                    # X-axis label
plt.ylabel('Avg Profit Margin (%)')             # Y-axis label

for i, v in enumerate(channel_margin.values):
    ax.text(
        i,                  # X position (bar index)
        v + 0.5,            # Y position (bar height + small offset)
        f"{v:.2f}%",        # Text label showing percentage with two decimals
        ha='center',        # Center-align the text horizontally
        fontweight='bold'   # Bold font for readability
    )
plt.tight_layout()
plt.show()
# -----------------------------------------------------------------------
# 13. Top and Bottom 10 states by Revenue

state_rev = df.groupby('state').agg(
    Revenvue=('Revenvue', 'sum'),          # Sum up revenue per state
    orders=('Order_Number', 'nunique')   # Count unique orders per state
).sort_values('Revenvue', ascending=False).head(10)  # Keep top 10 by revenue

# Plot 1: Top 10 states by revenue (scaled to millions)
plt.figure(figsize=(15, 4))
sns.barplot(
    x=state_rev.index,                   # X-axis: state names
    y=state_rev['Revenvue'] / 1e6,        # Y-axis: revenue in millions
    palette='coolwarm'                   # Color palette
)
plt.title('Top 10 States by Revenue')     # Chart title
plt.xlabel('State')                       # X-axis label
plt.ylabel('Total Revenue (Million USD)') # Y-axis label
plt.tight_layout()                        # Adjust layout
plt.show()                                # Display the plot

# Plot 2: Top 10 states by number of orders
plt.figure(figsize=(15, 4))
sns.barplot(
    x=state_rev.index,                   # X-axis: state names
    y=state_rev['orders'],               # Y-axis: order counts
    palette='coolwarm'                   # Color palette
)
plt.title('Top 10 States by Number of Orders')  # Chart title
plt.xlabel('State')                              # X-axis label
plt.ylabel('Order Count')                        # Y-axis label
plt.tight_layout()                               # Adjust layout
plt.show()          
# ----------------------------------------------------------------
#  14. Customer Segmentation: Revenue vs. Profit Margin

# Aggregate metrics per customer
cust_summary = df.groupby('Customer_Names').agg(
    total_revenue=('Revenvue', 'sum'),
    total_profit=('Profit', 'sum'),
    avg_margin=('Profit_margin_percent', 'mean'),
    orders=('Order_Number', 'nunique')
)

# Convert revenue to millions
cust_summary['total_revenue_m'] = cust_summary['total_revenue'] / 1e6

plt.figure(figsize=(7, 5))

# Bubble chart with revenue in millions
sns.scatterplot(
    data=cust_summary,
    x='total_revenue_m',        # <-- use revenue in millions
    y='avg_margin',
    size='orders',
    sizes=(20, 200),
    alpha=0.7
)

plt.title('Customer Segmentation: Revenue vs. Profit Margin')
plt.xlabel('Total Revenue (Million USD)')  # <-- updated label
plt.ylabel('Avg Profit Margin (%)')

plt.tight_layout()
plt.show()
# --------------------------------------------------------------------
#  15. Correlation Heatmap of Numeric Features

num_cols = ['Order_Quantity', 'Unit_Price', 'Revenvue', 'Total_Unit_Cost', 'Profit']

corr = df[num_cols].corr()

plt.figure(figsize=(6,4))

sns.heatmap(
    corr,           # Data: correlation matrix
    annot=True,     # Display the correlation coefficients on the heatmap
    fmt=".2f",      # Format numbers to two decimal places
    cmap='viridis'  # Color palette for the heatmap
)

plt.title('Correlation Matrix')

plt.tight_layout()
plt.show()

# ---------------------------------------------------------------------------------------------
# 7. Profit Margin % vs. Unit Price

# Calculate profit margin percentage for each record
df['Profit_margin_percent'] = (df['Profit'] / df['Revenvue']) * 100

# Set the figure size for clarity
plt.figure(figsize=(6,4))

# Plot unit price vs. profit margin percentage
plt.scatter(
    df['Unit_Price'],            # X-axis: unit price in USD
    df['Profit_margin_percent'],     # Y-axis: profit margin percentage
    alpha=0.6,                   # Transparency level for overlapping points
    color='green'                # Point color
)

# Add title and axis labels
plt.title('Profit Margin % vs. Unit Price')  # Chart title
plt.xlabel('Unit Price (USD)')                # X-axis label
plt.ylabel('Profit Margin (%)')               # Y-axis label

# Adjust layout to prevent clipping
plt.tight_layout()

# Display the plot
plt.show()

# Export Final DataFrame to CSV
# df.to_csv('Sales_data(EDA Exported).csv', index=False)