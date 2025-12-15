"""Plotting referendum results in pandas.

In short, we want to make beautiful map to report results of a referendum. In
some way, we would like to depict results with something similar to the maps
that you can find here:
https://github.com/x-datascience-datacamp/datacamp-assignment-pandas/blob/main/example_map.png

To do that, you will load the data as pandas.DataFrame, merge the info and
aggregate them by regions and finally plot them on a map using `geopandas`.
"""
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt


def load_data():
    """Load data from the CSV files referundum/regions/departments."""
    referendum = pd.read_csv(
        "data/referendum.csv",
        sep=";",
        dtype={"Department code": str},
    )
    regions = pd.read_csv("data/regions.csv", dtype={"code": str})
    departments = pd.read_csv(
        "data/departments.csv",
        dtype={"code": str, "region_code": str},
    )

    return referendum, regions, departments


def merge_regions_and_departments(regions, departments):
    """Merge regions and departments in one DataFrame.

    The columns in the final DataFrame should be:
    ['code_reg', 'name_reg', 'code_dep', 'name_dep']
    """
    regions = regions.copy()
    departments = departments.copy()

    regions = regions.rename(columns={"code": "code_reg", "name": "name_reg"})
    departments = departments.rename(
        columns={"code": "code_dep", "name": "name_dep"}
    )

    regions["code_reg"] = regions["code_reg"].astype(str)
    departments["code_dep"] = departments["code_dep"].astype(str)
    departments["region_code"] = departments["region_code"].astype(str)

    merged = departments.merge(
        regions[["code_reg", "name_reg"]],
        left_on="region_code",
        right_on="code_reg",
        how="left",
    )

    return merged[["code_reg", "name_reg", "code_dep", "name_dep"]]


def merge_referendum_and_areas(referendum, regions_and_departments):
    """Merge referendum and regions_and_departments in one DataFrame.

    You can drop the lines relative to DOM-TOM-COM departments, and the
    french living abroad, which all have a code that contains `Z`.

    DOM-TOM-COM departments are departements that are remote from metropolitan
    France, like Guadaloupe, Reunion, or Tahiti.
    """
    referendum = referendum.copy()
    regions_and_departments = regions_and_departments.copy()

    referendum = referendum[~referendum["Department code"].str.contains("Z")]
    referendum["code_dep"] = referendum["Department code"].str.zfill(2)
    regions_and_departments["code_dep"] = (
        regions_and_departments["code_dep"].astype(str)
    )

    merged = referendum.merge(
        regions_and_departments, on="code_dep", how="left"
    )

    ordered_columns = [
        "Department code",
        "Department name",
        "Town code",
        "Town name",
        "Registered",
        "Abstentions",
        "Null",
        "Choice A",
        "Choice B",
        "code_dep",
        "code_reg",
        "name_reg",
        "name_dep",
    ]

    return merged[ordered_columns]


def compute_referendum_result_by_regions(referendum_and_areas):
    """Return a table with the absolute count for each region.

    The return DataFrame should be indexed by `code_reg` and have columns:
    ['name_reg', 'Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B']
    """
    vote_columns = [
        "Registered",
        "Abstentions",
        "Null",
        "Choice A",
        "Choice B",
    ]

    grouped = referendum_and_areas.groupby("code_reg").agg(
        {"name_reg": "first", **{col: "sum" for col in vote_columns}}
    )

    return grouped[["name_reg"] + vote_columns]


def plot_referendum_map(referendum_result_by_regions):
    """Plot a map with the results from the referendum.

    * Load the geographic data with geopandas from `regions.geojson`.
    * Merge these info into `referendum_result_by_regions`.
    * Use the method `GeoDataFrame.plot` to display the result map. The results
      should display the rate of 'Choice A' over all expressed ballots.
    * Return a gpd.GeoDataFrame with a column 'ratio' containing the results.
    """
    regions_geo = gpd.read_file("data/regions.geojson")

    results = (
        referendum_result_by_regions.reset_index()
        .rename(columns={"code_reg": "code"})
    )

    gdf = regions_geo.merge(results, on="code", how="left")
    gdf["ratio"] = gdf["Choice A"] / (gdf["Choice A"] + gdf["Choice B"])

    gdf.plot(column="ratio", legend=True)

    return gdf


if __name__ == "__main__":

    referendum, df_reg, df_dep = load_data()
    regions_and_departments = merge_regions_and_departments(
        df_reg, df_dep
    )
    referendum_and_areas = merge_referendum_and_areas(
        referendum, regions_and_departments
    )
    referendum_results = compute_referendum_result_by_regions(
        referendum_and_areas
    )
    print(referendum_results)

    plot_referendum_map(referendum_results)
    plt.show()
