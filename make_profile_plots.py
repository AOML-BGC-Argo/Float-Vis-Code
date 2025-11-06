#!/usr/bin/env python
# coding: utf-8

import numpy as np
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime
from PIL import Image

from bgcargo_conversion_maps import *
# ### {PARAM}_Multicycle and {PARAM}_QC and {PARAM}_Anomoly figure funtion declarations

def get_sample_prof_idx(temp_list, n):
    idx = np.round(np.linspace(0, len(temp_list) - 1, n)).astype(int)
    return [temp_list[i] for i in idx]

def make_PARAM_PRES_fig ( float_map_inst, PARAM, color_scheme):
    wmo = float_map_inst['wmoID_str']
    PRES_ADJUSTED_values = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")['PRES_ADJUSTED'].apply(lambda x: x.to_numpy())
    PARAM_ADJUSTED_values = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")[f'{PARAM}_ADJUSTED'].apply(lambda x: x.to_numpy())
    
    #unique_profiles =float_map_inst["NPROF_list"]
    unique_profiles = [
        idx for idx, values in PARAM_ADJUSTED_values.items()
        if any(not pd.isna(v) for v in values)
    ]

    if not unique_profiles: 
        print(f"No {wmo} {PARAM} data")
        return go.Figure(layout=go.Layout(
            width=800, 
            height=800,
            title=f"No {PARAM}_ADJUSTED data available for this float."
        ))
    
    max_profile_num = max(unique_profiles) +1
    prof_date_map = dict(zip(float_map_inst['NPROF_list'], float_map_inst['JULD_list']))
    prof_date_map = {p: prof_date_map[p] for p in unique_profiles if p in prof_date_map}

    
    color_scale = float_map_inst["colors"][color_scheme]["hex_colors"]
    color_scale = [f'{str(hex_string)}' for hex_string in color_scale]
    color_scale_pl = float_map_inst["colors"][color_scheme]["plotly_colors"]
    color_scale=color_scale[:len(prof_date_map)+1]
    color_scale_pl=color_scale_pl[:len(prof_date_map)+1]

    
    PDM_list = list(float_map_inst['PDM_MAP'][PARAM].values())
    data_mode = " "
    data_mode_mode = max(PDM_list, key=PDM_list.count)

    sub_profile_list =  get_sample_prof_idx( list(prof_date_map.keys()), 5)
    sub_profile_list = [sub_prof + 1 for sub_prof in sub_profile_list]
    sub_date_list = get_sample_prof_idx( list(prof_date_map.values()), 5)
    sub_color_list = get_sample_prof_idx( color_scale, 5)


    if data_mode_mode == "D" or data_mode_mode == "d":
        data_mode = "Delayed"
    elif data_mode_mode == "A" or data_mode_mode == "a":
        data_mode = "Adjusted"
    elif data_mode_mode == "R" or data_mode_mode == "r":
        data_mode = "Real"

    
    fig_param_pres = go.Figure()
    #print(len(color_scale_pl))
    #print(unique_profiles)

    for profile_number in unique_profiles: 
        #print(profile_number)
        rgb_str=color_scale_pl[profile_number][1]
        opacity = 0.5 #color_scale_pl[profile_number][0]#opacity = 0.5, color_scale_pl[profile_number][0]
        line_width = 1.25 #+2*float(color_scale_pl[profile_number][0])
        if profile_number+1 in sub_profile_list: #profile_number in unique_profiles[-3:] or 
            opacity = 0.5
            line_width = 1.25
        if profile_number+1 == max_profile_num:
            line_width = 2.5
            opacity = 1
        rgba_str = rgb_str.replace('rgb', 'rgba').replace(')', f',{opacity})')

        
        prof_PARAM_ADJUSTED_values = PARAM_ADJUSTED_values[profile_number]
        prof_PRES_ADJUSTED_values  = PRES_ADJUSTED_values[profile_number]
        mask = (~np.isnan(prof_PARAM_ADJUSTED_values)) & (prof_PARAM_ADJUSTED_values != "") #( prof_PARAM_ADJUSTED_values != None)
        prof_PARAM_ADJUSTED_values = prof_PARAM_ADJUSTED_values[mask]
        prof_PRES_ADJUSTED_values  = prof_PRES_ADJUSTED_values[mask]
        fig_param_pres = fig_param_pres.add_trace(go.Scatter(
                                                x=prof_PARAM_ADJUSTED_values, #PARAM_ADJUSTED_values[profile_number],
                                                y=prof_PRES_ADJUSTED_values,#PRES_ADJUSTED_values[profile_number],
                                                mode='lines+markers',
                                                name=f"Profile {profile_number+1}",
                                                showlegend=False,
                                                line=dict(
                                                    width= line_width,
                                                    color=rgba_str
                                                ),
                                                marker=dict(
                                                    size=1,
                                                    color= rgba_str, #* len(PARAM_ADJUSTED_values[profile_number]),
                                                    showscale=False,
                                                    line=dict(
                                                        width=1,
                                                        color= rgba_str, #* len(PARAM_ADJUSTED_values[profile_number]),
                                                        )
                                                ),
                                                #hovertemplate=(
                                                #    'Temp: %{x} °C<br>'
                                                #    'Salinity: %{y} PSU<br>'
                                                #    'Density: %{marker.color:.2f}<extra></extra>'
                                                #)
                                                )
                                       )
       


    
    colorbar_trace = go.Scatter(
        x=[None],
        y=[None],
        mode='markers',
        marker=dict(
            colorscale= sub_color_list, #color_scale,
            showscale=True,
            size = 0, 
            cmin=0,
            cmax=max_profile_num+1,
            colorbar=dict(
                thickness=10,
                ticklen= 4,
                len=0.97,             
                lenmode="fraction",   
                y=0.5,                
                yanchor="middle",     
                ticks="",#outside",#"inside", 
                tickwidth=2,
                tickcolor="black",
                tickvals= sub_profile_list,
                ticktext= [f"     Profile {prof_num}<br>    ({date.strftime('%Y-%m-%d')})" for prof_num, date in zip(sub_profile_list, sub_date_list)], 
                #outlinewidth=0
            )
        ),
        hoverinfo='none',
        showlegend=False
    )
    fig_param_pres.add_trace(colorbar_trace)

    cmin = 0
    cmax = max_profile_num + 1
    colorbar_y = 0.5       
    colorbar_len = .95 

    for val, col in zip(sub_profile_list, sub_color_list):
        y_norm = (colorbar_y - colorbar_len/2) + ((val - cmin) / (cmax - cmin)) * colorbar_len
        fig_param_pres.add_shape(
            type="rect",#"line",
            x0=1.06, x1=1.08, 
            y0=y_norm-0.005, y1=y_norm+0.005,  
            xref="paper", yref="paper",
            fillcolor=col,
            line=dict(color="black", width=1),
            layer="above"
        )
    
    fig_param_pres.update_layout(
        width=800, 
        height=800,
        title=f"{float_map_inst['wmoID_str']}: {PARAM} ADJUSTED ({data_mode} Mode)",
        title_x=0.5,
        xaxis_title=f"{PARAM} ADJUSTED {param_units_map.get(PARAM)}",
        yaxis_title="Pressure ADJUSTED (dbar)",
        plot_bgcolor='white',
        paper_bgcolor='white', 
        xaxis = dict( 
            showgrid=True, 
            gridcolor='lightgray',
            gridwidth=1, ),
        yaxis = dict ( 
            showgrid=True, 
            gridcolor='lightgray',
            gridwidth=1, ),
    )
    fig_param_pres.update_yaxes(autorange='reversed')

    #add current/made on date bottom left
    current_date= datetime.now().strftime("%Y-%m-%d")
    fig_param_pres.add_annotation(
            text=f"Figure Created: {current_date}",
            xref="paper", yref="paper",
            x=0, y=0,
            xanchor="left", yanchor="top",
            showarrow=False,
            font=dict(size=12),
            xshift=-50, yshift=-60
    )
    #add first profile and last profile Date
    first_prof = next(iter(prof_date_map))
    first_date = prof_date_map[first_prof].strftime('%Y-%m-%d')
    last_prof = next(reversed(prof_date_map))
    last_date = prof_date_map[last_prof].strftime('%Y-%m-%d')
    
   #fig_param_pres.add_annotation(
   #        text=f"Cycle {first_prof+1}:  {first_date}",
   #        xref="paper", yref="paper",
   #        x=1, y=0,
   #        xanchor="left", yanchor="bottom",
   #        showarrow=False,
   #        font=dict(size=12),
   #        xshift=-10, yshift=-20
   #)
   #fig_param_pres.add_annotation(
   #        text=f"Cycle {last_prof+1}:  {last_date}",
   #        xref="paper", yref="paper",
   #        x=1, y=1,
   #        xanchor="left", yanchor="bottom",
   #        showarrow=False,
   #        font=dict(size=12),
   #        xshift=-10, yshift=10
   #)

    #add logo
    logo = Image.open("/Users/madison.soden/Pictures/noaa_25_logo3.png")
    fig_param_pres.add_layout_image(
        dict(
            source=logo,
            xref="paper", yref="paper",
            x=1, y=0.05,
            opacity=0.5, 
            xanchor="right", yanchor="bottom",
            sizex=0.1, sizey=0.1,
            layer="above"
        )
    )

    
    #fig_param_pres.show()
    
   #fig_param_pres.write_image(
   #    f"Pictures/{float_map_inst['wmoID_str']}/{float_map_inst['wmoID_str']}_{PARAM}_multi_prof.png",
   #    format="png",
   #    width=800,
   #    height=800,
   #    scale=2
   #)
    return fig_param_pres





def make_PARAM_Anomoly_fig ( float_map_inst, PARAM, color_scheme):
    wmo =  float_map_inst['wmoID_str']
    PRES_ADJUSTED_values = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")['PRES_ADJUSTED'].apply(lambda x: x.to_numpy())
    PARAM_ADJUSTED_values = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")[f'{PARAM}_ADJUSTED'].apply(lambda x: x.to_numpy())
    PARAM_values          = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")[f'{PARAM}'].apply(lambda x: x.to_numpy())
    
    #unique_profiles =float_map_inst["NPROF_list"]
    unique_profiles = [
        idx for idx, values in PARAM_ADJUSTED_values.items()
        if any(not pd.isna(v) for v in values)
    ]
    if not unique_profiles: 
        print(f"No {wmo} {PARAM} data")
        return go.Figure(layout=go.Layout(
            width=800, 
            height=800,
            title=f"No {PARAM}_ADJUSTED data available for this float."
        ))
        
    max_profile_num = max(unique_profiles) +1
    prof_date_map = dict(zip(float_map_inst['NPROF_list'], float_map_inst['JULD_list']))
    prof_date_map = {p: prof_date_map[p] for p in unique_profiles if p in prof_date_map}

    
    color_scale = float_map_inst["colors"][color_scheme]["hex_colors"]
    color_scale = [f'{str(hex_string)}' for hex_string in color_scale]
    color_scale_pl = float_map_inst["colors"][color_scheme]["plotly_colors"]
    color_scale=color_scale[:len(prof_date_map)+1]
    color_scale_pl=color_scale_pl[:len(prof_date_map)+1]

    
    PDM_list = list(float_map_inst['PDM_MAP'][PARAM].values())
    data_mode = " "
    data_mode_mode = max(PDM_list, key=PDM_list.count)

    sub_profile_list =  get_sample_prof_idx( list(prof_date_map.keys()), 5)
    sub_profile_list = [sub_prof + 1 for sub_prof in sub_profile_list]
    sub_date_list = get_sample_prof_idx( list(prof_date_map.values()), 5)
    sub_color_list = get_sample_prof_idx( color_scale, 5)

    
    if data_mode_mode == "D" or data_mode_mode == "d":
        data_mode = "Delayed"
    elif data_mode_mode == "A" or data_mode_mode == "a":
        data_mode = "Adjusted"
    elif data_mode_mode == "R" or data_mode_mode == "r":
        data_mode = "Real"


    fig_param_anomoly = go.Figure()
    for profile_number in unique_profiles: 
        rgb_str=color_scale_pl[profile_number][1]
        opacity = 0.5 #color_scale_pl[profile_number][0]#opacity = 0.5, color_scale_pl[profile_number][0]
        line_width = 1.25 #+2*float(color_scale_pl[profile_number][0])
        if profile_number+1 in sub_profile_list: #profile_number in unique_profiles[-3:] or 
            opacity = 0.5
            line_width = 1.25
        if profile_number+1 == max_profile_num:
            line_width = 2.5
            opacity = 1
        rgba_str = rgb_str.replace('rgb', 'rgba').replace(')', f',{opacity})')
        
        prof_PARAM_ADJUSTED_values = PARAM_ADJUSTED_values[profile_number]
        prof_PARAM_values = PARAM_values[profile_number]
        prof_PRES_ADJUSTED_values  = PRES_ADJUSTED_values[profile_number]
        mask = (~np.isnan(prof_PARAM_ADJUSTED_values)) & (prof_PARAM_ADJUSTED_values != "") #( prof_PARAM_ADJUSTED_values != None)
        prof_PARAM_ADJUSTED_values = prof_PARAM_ADJUSTED_values[mask]
        prof_PARAM_values = prof_PARAM_values[mask]
        prof_PRES_ADJUSTED_values  = prof_PRES_ADJUSTED_values[mask]
        prof_PARAM_anomoly = prof_PARAM_ADJUSTED_values - prof_PARAM_values
        fig_param_anomoly = fig_param_anomoly.add_trace(go.Scatter(
                                                x=prof_PARAM_ADJUSTED_values - prof_PARAM_values, #PARAM_ADJUSTED_values[profile_number],
                                                y=prof_PRES_ADJUSTED_values, #PRES_ADJUSTED_values[profile_number],
                                                mode='lines+markers',
                                                name=f"Profile {profile_number+1}",
                                                showlegend=False,
                                                line=dict(
                                                    width= line_width,
                                                    color=rgba_str
                                                ),
                                                marker=dict(
                                                    size=1,
                                                    color= color_scale[profile_number], #* len(PARAM_ADJUSTED_values[profile_number]),
                                                    showscale=False,
                                                    line=dict(
                                                        width=1,
                                                        color= color_scale[profile_number] #* len(PARAM_ADJUSTED_values[profile_number]),
                                                        )
                                                ),
                                                #hovertemplate=(
                                                #    'Temp: %{x} °C<br>'
                                                #    'Salinity: %{y} PSU<br>'
                                                #    'Density: %{marker.color:.2f}<extra></extra>'
                                                #)
                                                )
                                       )
    
    colorbar_trace = go.Scatter(
        x=[None],
        y=[None],
        mode='markers',
        marker=dict(
            colorscale= sub_color_list, #color_scale,
            showscale=True,
            size = 0, 
            cmin=0,
            cmax=max_profile_num+1,
            colorbar=dict(
                thickness=10,
                ticklen= 4,
                len=0.97,            
                lenmode="fraction",  
                y=0.5,               
                yanchor="middle",    
                ticks="",#outside",#"inside", 
                tickwidth=2,
                tickcolor="black",
                tickvals= sub_profile_list,
                ticktext= [f"     Profile {prof_num}<br>    ({date.strftime('%Y-%m-%d')})" for prof_num, date in zip(sub_profile_list, sub_date_list)], 
                #outlinewidth=0
            )
        ),
        hoverinfo='none',
        showlegend=False
    )
    fig_param_anomoly.add_trace(colorbar_trace)

    cmin = 0
    cmax = max_profile_num + 1
    colorbar_y = 0.5       
    colorbar_len = .95 

    for val, col in zip(sub_profile_list, sub_color_list):
        y_norm = (colorbar_y - colorbar_len/2) + ((val - cmin) / (cmax - cmin)) * colorbar_len
        fig_param_anomoly.add_shape(
            type="rect",#"line",
            x0=1.06, x1=1.08, 
            y0=y_norm-0.005, y1=y_norm+0.005,  
            xref="paper", yref="paper",
            fillcolor=col,
            line=dict(color="black", width=1),
            layer="above"
        )

    fig_param_anomoly.add_trace(colorbar_trace)
    
    fig_param_anomoly.update_layout(
        width=800, 
        height=800,
        title=f"{wmo}: Operational performance plot - {PARAM} Anomaly ({data_mode}-Raw)", #Operational performance plots - Anomaly (Adjusted-Raw)
        title_x=0.5,
        xaxis_title=f"{PARAM} ADJUSTED {param_units_map.get(PARAM)}",
        yaxis_title="Pressure ADJUSTED (dbar)",
        plot_bgcolor='white',
        paper_bgcolor='white',
        xaxis = dict( 
            showgrid=True, 
            gridcolor='lightgray',
            gridwidth=1, ),
        yaxis = dict ( 
            showgrid=True, 
            gridcolor='lightgray',
            gridwidth=1, ),
    )
    fig_param_anomoly.update_yaxes(autorange='reversed')

    #add current/made on date bottom left
    current_date= datetime.now().strftime("%Y-%m-%d")
    fig_param_anomoly.add_annotation(
            text=f"Figure Created: {current_date}",
            xref="paper", yref="paper",
            x=0, y=0,
            xanchor="left", yanchor="top",
            showarrow=False,
            font=dict(size=12),
            xshift=-50, yshift=-60
    )
    #add first profile and last profile Date
    #first_prof = next(iter(prof_date_map))
    #first_date = prof_date_map[first_prof].strftime('%Y-%m-%d')
    #last_prof = next(reversed(prof_date_map))
    #last_date = prof_date_map[last_prof].strftime('%Y-%m-%d')
    #fig_param_anomoly.add_annotation(
    #        text=f"Cycle {first_prof+1}:  {first_date}",
    #        xref="paper", yref="paper",
    #        x=1, y=0,
    #        xanchor="left", yanchor="bottom",
    #        showarrow=False,
    #        font=dict(size=12),
    #        xshift=-10, yshift=-20
    #)
    #fig_param_anomoly.add_annotation(
    #        text=f"Cycle {last_prof+1}:  {last_date}",
    #        xref="paper", yref="paper",
    #        x=1, y=1,
    #        xanchor="left", yanchor="bottom",
    #        showarrow=False,
    #        font=dict(size=12),
    #        xshift=-10, yshift=10
    #)

    #add logo
    logo = Image.open("/Users/madison.soden/Pictures/noaa_25_logo3.png")
    fig_param_anomoly.add_layout_image(
        dict(
            source=logo,
            xref="paper", yref="paper",
            x=1, y=0.05,
            opacity=0.5, 
            xanchor="right", yanchor="bottom",
            sizex=0.1, sizey=0.1,
            layer="above"
        )
    )
    
    #fig_param_anomoly.show()
   #fig_param_anomoly.write_image(
   #    f"Pictures/{wmo}/{wmo}_{PARAM}_anomoly.png",
   #    format="png",
   #    width=800,
   #    height=800,
   #    scale=2
   #)
    return fig_param_anomoly
    



def make_PARAM_QC_fig( float_map_inst, PARAM):

    wmo=  float_map_inst['wmoID_str'] 
    PRES_ADJUSTED_values = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")['PRES_ADJUSTED'].apply(lambda x: x.to_numpy())
    PARAM_ADJUSTED_values = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")[f'{PARAM}_ADJUSTED'].apply(lambda x: x.to_numpy())
    PARAM_ADJUSTED_qc = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")[f'{PARAM}_ADJUSTED_QC'].apply(lambda x: x.to_numpy())
    PARAM_values = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")[f'{PARAM}'].apply(lambda x: x.to_numpy())
    PARAM_qc = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")[f'{PARAM}_QC'].apply(lambda x: x.to_numpy())
    
    unique_profiles =float_map_inst["NPROF_list"]
    adjusted_profiles = []
    adjusted_profiles = [
        idx for idx, values in PARAM_ADJUSTED_values.items()
        if any(not pd.isna(v) for v in values)
    ]
    #if not adjusted_profiles: 
    #    
    #    print(f"No {wmo} {PARAM} ADJUSTED data")
    #    return go.Figure(layout=go.Layout(
    #        width=800, 
    #        height=800,
    #        title=f"No {PARAM}_ADJUSTED data available for this float."
    #    ))
    #
    last_adjusted_profile =0
    if adjusted_profiles: 
        last_adjusted_profile = adjusted_profiles[-1]+.5
    
   
    
    max_profile_num = max(unique_profiles) +1


    
    PDM_list = list(float_map_inst['PDM_MAP'][PARAM].values())
    data_mode = " "
    data_mode_mode = max(PDM_list, key=PDM_list.count)

    
    colors_adjusted_qc = [[position_qc_color_map.get(qc_flag, '#ff0000') for qc_flag in row] for row in PARAM_ADJUSTED_qc]
    colors_qc          = [[position_qc_color_map.get(qc_flag, '#ff0000') for qc_flag in row] for row in PARAM_qc]
    #filtered_data = [
    ##    (param, pres, qc)
    #  # for param, pres, qc in zip(PARAM_ADJUSTED_values, PRES_ADJUSTED_values, PARAM_ADJUSTED_qc)
    #   # if (param != -10000000000.0 )
    #]

    #Unzip 
    #PARAM_ADJUSTED_values_filtered, PRES_ADJUSTED_values_filtered, PARAM_ADJUSTED_qc_filtered = zip(*filtered_data)
    
    
    fig_param_qc = go.Figure()
    for profile_number in unique_profiles: 
        prof_PARAM_ADJUSTED_values = PARAM_ADJUSTED_values[profile_number]
        prof_PARAM_values = PARAM_values[profile_number]
        prof_PRES_ADJUSTED_values  = PRES_ADJUSTED_values[profile_number]
        
        if profile_number+1 in adjusted_profiles:
            prof_PARAM_ADJUSTED_qc     = PARAM_ADJUSTED_qc[profile_number]
            prof_colors_qc             = colors_adjusted_qc[profile_number] 
          
        else :
            prof_PARAM_ADJUSTED_qc     = PARAM_qc[profile_number]
            prof_colors_qc             = colors_qc[profile_number] 
      
        
        mask = (~np.isnan(prof_PARAM_ADJUSTED_values)) & (prof_PARAM_ADJUSTED_values != "") #( prof_PARAM_ADJUSTED_values != None)
        
        prof_PARAM_ADJUSTED_values = prof_PARAM_ADJUSTED_values[mask]
        prof_PARAM_ADJUSTED_qc     = prof_PARAM_ADJUSTED_qc[mask]
        prof_PRES_ADJUSTED_values  = prof_PRES_ADJUSTED_values[mask]
        prof_colors_qc             = [color for color, m in zip(prof_colors_qc, mask) if m]#prof_colors_qc[mask]
        
        x_place_holder = [profile_number + 1] * len(prof_PRES_ADJUSTED_values)#[profile_number + 1] * len(PRES_ADJUSTED_values[profile_number])
        #param_qc = PARAM_ADJUSTED_qc[profile_number]
        fig_param_qc = fig_param_qc.add_trace(go.Scatter(
                                                x=x_place_holder,
                                                y= prof_PRES_ADJUSTED_values, #PRES_ADJUSTED_values[profile_number],
                                                mode='markers',
                                                name=f"Profile {profile_number+1}",
                                                showlegend=False,
                                                marker=dict(
                                                    size=4,
                                                    color= prof_colors_qc, #colors_qc[profile_number],
                                                    showscale=False,
                                                ),
                                                #hovertemplate=(
                                                #    'Temp: %{x} °C<br>'
                                                #    'Salinity: %{y} PSU<br>'
                                                #    'Density: %{marker.color:.2f}<extra></extra>'
                                                #)
                                                )
                                       )
    
    for qc_code, hex_color in label_qc_color_map.items():
        fig_param_qc.add_trace(go.Scatter(
                            x=[None],
                            y=[None],
                            mode='markers',
                            marker=dict(size=10, color=hex_color),
                            name=f"QC {qc_code}",
                            showlegend=True)
                     )
    fig_param_qc.add_shape(
        type="line",
        x0=last_adjusted_profile, x1=last_adjusted_profile,         
        y0=0.05, y1=1,           
        xref="x",             
        yref="paper",         
        line=dict(color="grey", width=2, dash="dash")
    )
    fig_param_qc.add_annotation(
        x=last_adjusted_profile,
        y=1.1,  # slightly above the top of the plotting area
        xref="x",
        yref="paper",
        text=f"Last _Adjusted Profile <br>{int(last_adjusted_profile)}",
        showarrow=False,
        font=dict(size=12, color="black", ),
        align="center",
    )
    
    fig_param_qc.update_layout(
        width=800, 
        height=600,
        title=f"{wmo}: {PARAM} QC",
        title_font_size=24,
        title_x=0.5,
        xaxis_title=f"{PARAM} Profile {param_units_map.get(PARAM)}",
        yaxis_title="PRESSURE ADJUSTED (dbar)",
        plot_bgcolor='white',
        paper_bgcolor='white'
    )
    fig_param_qc.update_yaxes(autorange='reversed')

        #add logo
    logo = Image.open("/Users/madison.soden/Pictures/noaa_25_logo3.png")
    fig_param_qc.add_layout_image(
        dict(
            source=logo,
            xref="paper", yref="paper",
            x=1.1, y=0.05,
            opacity=0.5, 
            xanchor="right", yanchor="bottom",
            sizex=0.1, sizey=0.1,
            layer="above"
        )
    )
    
    #add current/made on date bottom left
    current_date= datetime.now().strftime("%Y-%m-%d")
    fig_param_qc.add_annotation(
            text=f"Figure Created: {current_date}",
            xref="paper", yref="paper",
            x=0, y=0,
            xanchor="left", yanchor="top",
            showarrow=False,
            font=dict(size=12),
            xshift=-50, yshift=-60
    )

    
    #fig_param_qc.write_image(
    #    f"Pictures/{wmo}/{wmo}_{PARAM}_qc.png",
    #    format="png",
    #    width=800,
    #    height=800,
    #    scale=2
    #)

    return fig_param_qc







