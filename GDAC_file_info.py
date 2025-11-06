import os
import glob
import netCDF4
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from plotly.subplots import make_subplots
from datetime import datetime
from PIL import Image

import bgcargo_conversion_maps as bgc_conversion


def add_format_version_sp(fig, format_ver_list, unique_profs, color_list): 
    unique_profs_1 = [ int(prof) + 1 for prof in unique_profs]
    fig.add_trace(go.Scatter(
                  x=unique_profs_1,
                  y=format_ver_list,
                  mode='markers',
                  marker_symbol = "circle",
                  marker_color = color_list,#"green",
                  marker_line_color = color_list,#"green", 
                  marker_size=5,
                  orientation='h',
                  showlegend=False,
                  ), 
        row=2, 
        col=1)
    fig.update_yaxes(title_text= "Version #", row=2, col=1)

def npdatetime_to_datetime(npdt):
    return pd.to_datetime(npdt).to_pydatetime()

def datetime_to_decimal_year(dt):
    year_start = datetime(dt.year, 1, 1)
    year_end = datetime(dt.year + 1, 1, 1)
    year_length = (year_end - year_start).total_seconds()
    elapsed = (dt - year_start).total_seconds()
    return dt.year + elapsed / year_length

def add_GDAC_update_date_sp(fig, date_update_list, unique_profs, color_list): 
    date_update_decimal = [datetime_to_decimal_year(npdatetime_to_datetime(d)) for d in date_update_list]
    unique_profs_1 = [ int(prof) + 1 for prof in unique_profs]
    fig.add_trace(go.Scatter(
                  x=unique_profs_1,
                  y=date_update_decimal,
                  mode='markers',
                  marker_symbol = "circle",
                  marker_color = color_list,#"green",
                  marker_line_color = color_list,#"green", 
                  marker_size=5,
                  orientation='h',
                  showlegend=False,
                  ), 
        row=1, 
        col=1)
    y_min, y_max = np.floor(min(date_update_decimal)), np.ceil(max(date_update_decimal))
    if y_min == y_max:
        y_min -= 0.25
        y_max += 0.25
    elif y_max - y_min < 0.5:
        mid = (y_max + y_min) / 2
        y_min = mid - 0.25
        y_max = mid + 0.25
    tick_vals = np.arange(y_min, y_max + 0.5, 0.5)
    if len(tick_vals) < 2:
        tick_vals = np.array([y_min, y_max])
    tick_texts = [f"{int(v)}" if v.is_integer() else f"{v:.1f}" for v in tick_vals]

        
    fig.update_yaxes(title_text="Date", 
                     row=1, col=1,
                     tickvals=tick_vals,
                     ticktext=tick_texts,
                     range=[y_min, y_max])

def sort_key(filename):
    parts = filename.split('_')
    try:
        numeric_part_str = parts[-1].split('.')[0]
        numeric_value = int(numeric_part_str)
    except (IndexError, ValueError):
        numeric_value = 0 
    return (filename, numeric_value)

def make_GDAC_file_info_fig( float_map_inst, B_download_dir_path, noaa_icon_png_path, redownload=True, show_grid=True) :#DRAFT
    """
    Begin making GDAC file info figure
    calls: 
    - make_subplots
    - add_Data_mode_sp(fig, gb)
    - add_positioning_system_sp(fig, gb)
    - update_layout_DMQC_STATUS( wmo , fig, gb, max_prof_depth, PARAM_LIST, subplotNumList, num_rows, prof_date_map)
    """
    
    wmo = float_map_inst['wmoID_str'] 
    unique_profs =float_map_inst["NPROF_list"]
   
    B_pattern = os.path.join(  "B*.nc")
    #print(B_pattern)
    #print(os.getcwd())
    
    os.chdir(B_download_dir_path)
    
    if redownload: file_list =  data_tools.get_B_nc(wmo, unique_profs)
    else: 
        os.chdir(f'{wmo}')
        file_list = glob.glob(B_pattern)

    file_list = sorted(file_list, key=sort_key)
    if not file_list:
        print(F"No B files for {wmo}. Trying file download")
        file_list =  data_tools.get_B_nc(wmo, unique_profs)
    #print(file_list)
    
    #making subplots
    num_rows = 2
    std_row_height = 1/num_rows
    row_heights_list = [ std_row_height] * num_rows
    subplot_titles_list = [f"{wmo}: Last GDAC File Update Date", F"{wmo}: Format Version of GDAC file"]
    
    fig = make_subplots(rows=num_rows, cols=1,
                        shared_xaxes=True, 
                        #x_title=f"Cycle Number",
                        shared_yaxes=False, 
                        vertical_spacing=0.15,
                        row_heights=row_heights_list,
                        subplot_titles=subplot_titles_list,
                        print_grid=False)

    data_mode_rank_map = {'D': 1, 'A': 2, 'R': 3}
    color_list = []
    for n in float_map_inst['NPROF_list']:
         df = float_map_inst['NPROF_NPARAM_df']
         result = df[df['N_PROF']==n]['PARAMETER_DATA_MODE'].unique()
         data_mode = min( result , key=lambda x: data_mode_rank_map.get(x, 99))
         color_list.append(bgc_conversion.data_type_color_map.get(data_mode))
        
    format_ver_list = [ ] 
    date_update_list = [ ] 
    for prof, filename in zip(unique_profs, file_list): 
        b_file = netCDF4.Dataset((filename), 'r')
        format_ver = b_file.variables["FORMAT_VERSION"][:]
        format_ver = netCDF4.chartostring(format_ver[:]) 
        format_ver_list.append(format_ver) 
        
        date_update = b_file.variables["DATE_UPDATE"][:]
        date_update = netCDF4.chartostring(date_update[:]) 
        dt = datetime.strptime(str(date_update), "%Y%m%d%H%M%S")
        np_dt = np.datetime64(dt)
        date_update_list.append(np_dt)
        #print(f"{prof}\n Ver: {format_ver} \n Date_update: {np_dt}")
        b_file.close()
        
    # add GDAC file update Date  
    add_GDAC_update_date_sp(fig, date_update_list, unique_profs, color_list)
        
    # add Format Version of GDAC file 
    add_format_version_sp(fig, format_ver_list, unique_profs, color_list)

    current_date= datetime.now().strftime("%Y-%m-%d")
    fig.add_annotation(
            text=f"Figure Created: {current_date}",
            xref="paper", yref="paper",
            x=0, y=0,
            xanchor="left", yanchor="top",
            showarrow=False,
            font=dict(size=12),
            xshift=-50, yshift=-60
    )
    
    fig.update_xaxes(title_text="Cycle Number", row=1, col=1, showticklabels=True)
    fig.update_xaxes(title_text="Cycle Number", row=2, col=1, showticklabels=True)
    
    fig.update_layout(
        width=600, 
        height=600,
        margin=dict(l=50, r=50, t=70, b=50))
    logo = Image.open(noaa_icon_png_path)
    
    fig.add_layout_image(
        dict(
            source=logo,
            xref="paper", yref="paper",
            x=-0.15, y=1.12, # x=0, y=1.05,
            opacity=0.5, 
            xanchor="left", yanchor="top",
            sizex=0.1, sizey=0.1,
            layer="above"
        )
    )

    #fig.show()
    os.chdir('/Users/madison.soden/BGCARGO_work/core_vis_project_ipynb')  

    return fig