"""
Helper functions for Toronto Major Crime Indecators Data Analysis Project.

This module contains reusable functions for data cleaning,
analysis, and visualization.
"""
# ------------Data Cleaning---------------------------------
import pandas as pd
import numpy as np

def clean_dataset(
    df,
    drop_cols=None,
    datetime_col=None,
    categorical_fill=None,
    geo_cols=None,
    id_cols=None
):
    """General data cleaning function.

    Parameters:
    df : DataFrame
    drop_cols : list, 
        Columns to drop
    datetime_col : str
        Name of datetime column
    categorical_fill : dict
        Example: {'premises_type': 'unknown'}
    geo_cols : list
        ['lat', 'long']
    id_cols : list
        ID columns to keep at front

    Returns:
    Cleaned DataFrame:
    1. Columns irrelevant to the analysis objective have been removed.
    2. Column names, categorical data, and date/time formats remain clear and consistent.
    3. New columns have been generated.
    4. Missing values ​have been filled or removed.
    5. Invalid geographic values are identified and removed.(Outlier Check)
    """

    df = df.copy()

    # 1. Drop columns
    if drop_cols:
        df = df.drop(columns=drop_cols, errors='ignore')

    # 2. Clean column names
    df.columns = (
        df.columns.str.strip()
                  .str.lower()
                  .str.replace(' ', '_')
    )

    # 3. Clean text columns
    text_cols = df.select_dtypes(include='object').columns
    for col in text_cols:
        df[col] = df[col].str.strip().str.lower()

    # 4. Handle datetime
    df['occ_date'] = pd.to_datetime(df['occ_date'], errors='coerce')
    df = df.dropna(subset=['occ_date'])

        #Extract time features (Generate new columns)
    df['occ_date'] = pd.to_datetime(df['occ_date']).dt.normalize()
    df['occ_year_g'] = df['occ_date'].dt.year
    df['occ_month_g'] = df['occ_date'].dt.month
    df['occ_day_g'] = df['occ_date'].dt.day
    df['occ_dow_g'] = df['occ_date'].dt.dayofweek
    df['occ_doy_g'] = df['occ_date'].dt.dayofyear

    # 5. Fill categorical missing values
    if categorical_fill:
        for col, value in categorical_fill.items():
            if col in df.columns:
                df[col] = df[col].fillna(value)

    # 6. Handle geographic columns
    if geo_cols:
        for col in geo_cols:
            if col in df.columns:
                df.loc[df[col] == 0, col] = np.nan

        df = df.dropna(subset=geo_cols)

    # 7. Reorder columns (optional)
    time_cols = ['occ_date','occ_year_g', 'occ_month_g', 'occ_day_g','occ_dow_g','occ_doy_g','occ_hour']
    location_cols = ['long_wgs84', 'lat_wgs84']
    unique_id_col = ['event_unique_id']
    other_cols = [col for col in df.columns if col not in time_cols + location_cols + unique_id_col]
    df = df[unique_id_col + time_cols + other_cols + location_cols]

    return df

# def clean_dataset(df):
#     """Clean the raw dataset and return a prepared DataFrame.

#     Parameters:
#         df:The raw DataFrame loaded from the CSV file.
    
    # Returns:
    #     A cleaned DataFrame:
    #     1. Columns irrelevant to the analysis objective have been removed.
    #     2. Column names, categorical data, and date/time formats remain clear and consistent.
    #     3. New columns have been generated.
    #     4. Missing values ​have been filled or removed.
    #     5. Invalid geographic values are identified and removed.(Outlier Check)
    # """
#     df = df.copy()

#     # 1. Drop irrelevant columns
#     df = df.drop(columns=[
#         'OBJECTID', 'REPORT_DATE', 'REPORT_YEAR',
#         'REPORT_MONTH', 'REPORT_DAY', 'REPORT_DOY','LOCATION_TYPE',
#         'REPORT_DOW', 'REPORT_HOUR', 'DIVISION',
#         'UCR_EXT', 'HOOD_158', 'NEIGHBOURHOOD_158',
#         'x', 'y'
#     ], errors='ignore')

#     # 2. Drop split time columns (use OCC_DATE instead)
#     df = df.drop(columns=[
#         'OCC_YEAR', 'OCC_MONTH', 'OCC_DAY',
#         'OCC_DOY', 'OCC_DOW'
#     ], errors='ignore')

#     # 3. Clean column names
#     df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')

#     # 4. Clean text columns
#     text_cols = df.select_dtypes(include='object').columns
#     for col in text_cols:
#         df[col] = df[col].str.strip().str.lower()

#     # 5. Handle datetime
#     df['occ_date'] = pd.to_datetime(df['occ_date'], errors='coerce')
#     df = df.dropna(subset=['occ_date'])

#     # 6. Extract time features (Generate new columns)
#     df['occ_date'] = pd.to_datetime(df['occ_date']).dt.normalize()
#     df['occ_year_g'] = df['occ_date'].dt.year
#     df['occ_month_g'] = df['occ_date'].dt.month
#     df['occ_day_g'] = df['occ_date'].dt.day
#     df['occ_dow_g'] = df['occ_date'].dt.dayofweek
#     df['occ_doy_g'] = df['occ_date'].dt.dayofyear

    # # 7. Reorder columns
    # time_cols = ['occ_date','occ_year_g', 'occ_month_g', 'occ_day_g','occ_dow_g','occ_doy_g','occ_hour']
    # location_cols = ['long_wgs84', 'lat_wgs84']
    # unique_id_col = ['event_unique_id']
    # other_cols = [col for col in df.columns if col not in time_cols + location_cols + unique_id_col]
    # df = df[unique_id_col + time_cols + other_cols + location_cols]

#     # 8. Fill categorical missing values
#     df['premises_type'] = df['premises_type'].fillna('unknown')

#     # 9. Handle invalid geographic values (0 → NaN)
#     df.loc[df['lat_wgs84'] == 0, 'lat_wgs84'] = np.nan
#     df.loc[df['long_wgs84'] == 0, 'long_wgs84'] = np.nan

#     # 10. Drop rows with invalid coordinates
#     df = df.dropna(subset=['lat_wgs84', 'long_wgs84'])

#     return df

# ---------Group Function-----------------------
def crimes_by_year(df):
    """Calculate the total number of crimes for each year.

    Parameters:
        df (DataFrame)

    Returns:
        A DataFrame with two columns:
        'occ_year_g': the year
        'count': the number of crimes in that year
    """
    return df.groupby('occ_year_g').size().reset_index(name='count').sort_values('count')

# ---------Pivot Table----------------------------------
def create_pivot_table(
    df,
    index_col,
    columns_col,
    values_col=None,
    aggfunc='size',
    fill_value=0,
    sort=True
):
    """
    Create a flexible pivot table
    
    Parameters:
        df (DataFrame)
        index_col (str)
        columns_col (str)
        values_col (str or None): column to aggregate (None for count)
        aggfunc: aggregation method (e.g., 'size', 'sum', 'mean')
        fill_value
        sort (bool)
    
    Returns:
        DataFrame
    """
    if aggfunc == 'size':
        pivot = df.pivot_table(
            index=index_col,
            columns=columns_col,
            aggfunc='size',
            fill_value=fill_value
        )
    else:
        pivot = df.pivot_table(
            index=index_col,
            columns=columns_col,
            values=values_col,
            aggfunc=aggfunc,
            fill_value=fill_value
        )

    if sort:
        pivot = pivot.loc[pivot.sum(axis=1).sort_values(ascending=False).index]

    return pivot

# ----------Plot Chart----------------------------------

import matplotlib.pyplot as plt

def plot_stacked_bar(
    data,
    title=None,
    xlabel=None,
    ylabel=None,
    legend_title=None,
    figsize=(10,6),
    rotate_xticks=True,
    show=True
):
    """
    Generic stacked bar chart function

    Parameters:
        data (DataFrame): pivot table
        title: chart title
        xlabel: x-axis label
        ylabel: y-axis label
        legend_title: legend title
        figsize: figure size
        rotate_xticks (bool): rotate x labels
        show (bool): whether to display plot

    Returns:
        fig, ax
    """
    fig, ax = plt.subplots(figsize=figsize)

    # plot
    data.plot(
        kind='bar',
        stacked=True,
        ax=ax
    )

    # labels
    if title:
        ax.set_title(title)
    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)

    # x ticks
    if rotate_xticks:
        ax.tick_params(axis='x', rotation=45)
        for label in ax.get_xticklabels():
            label.set_ha('right')

    # legend
    if legend_title:
        ax.legend(title=legend_title)
    else:
        ax.legend()

    fig.tight_layout()

    plt.show()

    return fig, ax

# ============Catgorical Data Encoder============================
import pandas as pd
from sklearn.preprocessing import OneHotEncoder

def ohe_preprocess(train_df, val_df, test_df, cat_columns):
    """Perform One-Hot Encoding on categorical columns and return processed datasets.
    
    Parameters:
    train_df, val_df, test_df: input datasets(already splitted)
    cat_columns: list of categorical columns to encode
    
    Returns:
    train_final, val_final, test_final dataset
    """
    
    # 1. Fit encoder on training data only
    encoder = OneHotEncoder(sparse_output=False, handle_unknown="ignore")
    encoder.fit(train_df[cat_columns])
    
    # 2. Transform datasets
    X_train_encoded = encoder.transform(train_df[cat_columns])
    X_val_encoded   = encoder.transform(val_df[cat_columns])
    X_test_encoded  = encoder.transform(test_df[cat_columns])
    
    # 3. Create DataFrames with feature names
    feature_names = encoder.get_feature_names_out(cat_columns)
    
    X_train_encoded_df = pd.DataFrame(X_train_encoded, columns=feature_names)
    X_val_encoded_df   = pd.DataFrame(X_val_encoded, columns=feature_names)
    X_test_encoded_df  = pd.DataFrame(X_test_encoded, columns=feature_names)
    
    # 4. Reset index to avoid mismatch issues
    train_df = train_df.reset_index(drop=True)
    val_df   = val_df.reset_index(drop=True)
    test_df  = test_df.reset_index(drop=True)
    
    # 5. Drop original categorical columns
    train_base = train_df.drop(columns=cat_columns)
    val_base   = val_df.drop(columns=cat_columns)
    test_base  = test_df.drop(columns=cat_columns)
    
    # 6. Concatenate
    train_final = pd.concat([train_base, X_train_encoded_df], axis=1)
    val_final   = pd.concat([val_base, X_val_encoded_df], axis=1)
    test_final  = pd.concat([test_base, X_test_encoded_df], axis=1)
    
    return train_final, val_final, test_final, encoder
