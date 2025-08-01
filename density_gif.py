import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import imageio.v2 as imageio
import os
import matplotlib.cm as cm
import matplotlib.colors as mcolors
import cartopy.crs as ccrs
import cartopy.feature as cfeature

# Load and prep
df = pd.read_csv("cleaned_storm_data.csv")
df['BEGIN_DATE'] = pd.to_datetime(df['BEGIN_DATE'], errors='coerce')
df = df.dropna(subset=['BEGIN_DATE'])
df['year'] = df['BEGIN_DATE'].dt.year
df['BEGIN_LON'] = pd.to_numeric(df['BEGIN_LON'], errors='coerce')
df['BEGIN_LAT'] = pd.to_numeric(df['BEGIN_LAT'], errors='coerce')
df = df.dropna(subset=['BEGIN_LON', 'BEGIN_LAT'])

os.makedirs("frames", exist_ok=True)

all_years = sorted(df['year'].unique())
year_min = all_years[0]
year_max = all_years[-1]

# Normalize for color mapping
norm = mcolors.Normalize(vmin=year_min, vmax=year_max)
colormap = cm.plasma

images = []

for year in all_years:
    # Make sure 5-year window is fully inside data range
    if year - 2 < year_min or year + 2 > year_max:
        continue

    window_df = df[(df['year'] >= year - 2) & (df['year'] <= year + 2)]

    if window_df.empty:
        print(f"No data for {year-2} to {year+2}, skipping.")
        continue

    rgba_color = colormap(norm(year))

    fig = plt.figure(figsize=(10, 6))
    ax = plt.axes(projection=ccrs.PlateCarree())
    ax.set_extent([-130, -60, 20, 55], crs=ccrs.PlateCarree())

    ax.add_feature(cfeature.LAND, facecolor='lightgrey')
    ax.add_feature(cfeature.OCEAN, facecolor='lightblue')
    ax.add_feature(cfeature.COASTLINE)
    ax.add_feature(cfeature.BORDERS, linestyle=':')
    ax.add_feature(cfeature.STATES, linewidth=0.5)

    sns.kdeplot(
        x=window_df['BEGIN_LON'],
        y=window_df['BEGIN_LAT'],
        fill=True,
        color=rgba_color,
        bw_adjust=1,
        levels=100,
        alpha=0.6,
        ax=ax
    )

    filename = f"frames/density_{year}.png"
    plt.title(f"Tornado Density: {year-2} to {year+2}", color='black')
    plt.savefig(filename, bbox_inches='tight')
    plt.close()

    images.append(imageio.imread(filename))

# Save the gif
imageio.mimsave("tornado_density_moving_avg.gif", images, duration=7.5, loop=0)

# Open the gif automatically on macOS
import subprocess
subprocess.run(["open", "tornado_density_moving_avg.gif"])

