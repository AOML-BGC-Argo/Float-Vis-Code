#!/usr/bin/env python
# coding: utf-8
import numpy as np
import gsw
import plotly.graph_objects as go
from datetime import datetime
from PIL import Image

from bgcargo_conversion_maps import *


def get_sample_prof_idx(temp_list, n):
    idx = np.round(np.linspace(0, len(temp_list) - 1, n)).astype(int)
    return [temp_list[i] for i in idx]

def make_Temp_PSAL_fig ( float_map_inst, color_scheme, potential_density_anomaly):
    
    wmo=  float_map_inst['wmoID_str']
    
    unique_profiles = float_map_inst["NPROF_list"]
    max_profile_num = max(unique_profiles) +1

    prof_date_map = dict(zip(float_map_inst['NPROF_list'], float_map_inst['JULD_list']))
    
    color_scale = float_map_inst["colors"][color_scheme]["hex_colors"]
    color_scale = [f'{str(hex_string)}' for hex_string in color_scale]

    PDM_list = list(float_map_inst['PDM_MAP']["TEMP"].values())

    SALINITY_ADJUSTED_values  = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")['PSAL_ADJUSTED'].apply(lambda x: x.to_numpy())
    TEMP_ADJUSTED_values      = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")['TEMP_ADJUSTED'].apply(lambda x: x.to_numpy())
    #PARAM_values              = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")[f'{PARAM}'].apply(lambda x: x.to_numpy())
    
    data_mode = " "
    data_mode_mode  = max(PDM_list, key=PDM_list.count)
    max_profile_num = max(unique_profiles) +1

    if data_mode_mode == "D" or data_mode_mode == "d":
        data_mode = "Delayed"
    elif data_mode_mode == "A" or data_mode_mode == "a":
        data_mode = "Adjusted"
    elif data_mode_mode == "R" or data_mode_mode == "r":
        data_mode = "Real"

    # Add density plot
    SALINITY_ADJUSTED_values  = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")['PSAL_ADJUSTED'].apply(lambda x: x.to_numpy())
    SALINITY_ADJUSTED_clean   = SALINITY_ADJUSTED_values.apply(lambda x: x[~np.isnan(x)])
    SALINITY_ADJUSTED_clean   = np.concatenate(SALINITY_ADJUSTED_clean.values)
    
    TEMP_ADJUSTED_values      = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")['TEMP_ADJUSTED'].apply(lambda x: x.to_numpy())
    TEMP_ADJUSTED_clean       = TEMP_ADJUSTED_values.apply(lambda x: x[~np.isnan(x)])
    TEMP_ADJUSTED_clean       = np.concatenate(TEMP_ADJUSTED_clean.values)
    
    smax = np.max(SALINITY_ADJUSTED_clean)
    smin = np.min(SALINITY_ADJUSTED_clean)
    tmax = np.max(TEMP_ADJUSTED_clean)
    tmin = np.min(TEMP_ADJUSTED_clean)
    
    xdim = int(round((smax-smin)/0.1+1,0))
    ydim = int(round((tmax-tmin)+1,0))
    dens = np.zeros((ydim,xdim))
    
    #ti = np.linspace(1,ydim-1,ydim)+tmin
    #si = np.linspace(1,xdim-1,xdim)*0.1+smin
    ti = np.linspace(tmin, tmax, ydim)
    si = np.linspace(smin, smax, xdim)
    SI, TI = np.meshgrid(si, ti)

    if potential_density_anomaly == "0":
        dens=gsw.sigma0(SI, TI)
    elif potential_density_anomaly =="1000":
        dens=gsw.sigma1(SI, TI)
    else:
        dens=gsw.sigma2(SI, TI)

    sub_profile_list =  get_sample_prof_idx( list(prof_date_map.keys()), 5)
    sub_profile_list = [sub_prof + 1 for sub_prof in sub_profile_list]
    sub_date_list = get_sample_prof_idx( list(prof_date_map.values()), 5)
    sub_color_list = get_sample_prof_idx( color_scale, 5)
    
    
    fig_temp_sal = go.Figure()
    
    fig_temp_sal = fig_temp_sal.add_trace(
            go.Contour(
                z=dens,      
                x=si,         
                y=ti,         
                colorscale=[
                    [0, "lightgrey"],  
                    [1, "lightgrey"]],
                contours=dict(
                    coloring="lines",   
                    showlabels=True,
                    labelfont=dict(
                        size=12,
                        color='black'       
                    )
                ),
                colorbar=dict(showticklabels=False, ticks = ""),
                line=dict(
                    width=2,               
                    color='dimgray'        
                ),
                showlegend=False,
                showscale=False,
            )
        )

    if potential_density_anomaly == "0":
         title_mode = f"sigma0"   # sigma0 symbol in LaTeX style
    elif potential_density_anomaly == "1000":
        title_mode = f"sigma1"
    else:
        title_mode = f"sigma2"
    
    color_scale_pl = float_map_inst["colors"][color_scheme]["plotly_colors"]
    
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
        
        fig_temp_sal = fig_temp_sal.add_trace(go.Scatter(
                                                x=SALINITY_ADJUSTED_values[profile_number],
                                                y=TEMP_ADJUSTED_values[profile_number],
                                                mode='lines',
                                                name=f"Profile {profile_number+1}",
                                                showlegend=False,
                                                marker=dict(
                                                    size=2,
                                                    color=color_scale[profile_number],
                                                    showscale=False,
                                                ),
                                                line = dict(
                                                    width=line_width,
                                                    color=rgba_str,
                                                )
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
    fig_temp_sal.add_trace(colorbar_trace)

    cmin = 0
    cmax = max_profile_num + 1
    colorbar_y = 0.5       
    colorbar_len = .95 

    for val, col in zip(sub_profile_list, sub_color_list):
        y_norm = (colorbar_y - colorbar_len/2) + ((val - cmin) / (cmax - cmin)) * colorbar_len
        fig_temp_sal.add_shape(
            type="rect",#"line",
            x0=1.06, x1=1.08, 
            y0=y_norm-0.005, y1=y_norm+0.005,  
            xref="paper", yref="paper",
            fillcolor=col,
            line=dict(color="black", width=1),
            layer="above"
        )

    fig_temp_sal.add_trace(colorbar_trace)
    #colorbar_trace = go.Scatter(
    #    x=[None],
    #    y=[None],
    #    mode='markers',
    #    marker=dict(
    #        colorscale= sub_color_list, #color_scale,
    #        showscale=True,
    #        size = 0, 
    #        cmin=1,
    #        cmax=max_profile_num+1,
    #        colorbar=dict(
    #            thickness=10,
    #            tickvals= sub_profile_list,#[1, max_profile_num], 
    #            ticktext= [f"Profile {prof_num} -  {date.strftime('%Y-%m-%d')}" for prof_num, date in zip(sub_profile_list, sub_date_list)], # [f'Profile 1', f'Profile {max_profile_num+1}'],
    #            outlinewidth=0
    #        )
    #    ),
    #    hoverinfo='none',
    #    showlegend=False
    #)
    #fig_temp_sal.add_trace(colorbar_trace)
    
    fig_temp_sal.update_layout(
        width=800, 
        height=800,
        title=f"{wmo}: T-S {title_mode} ({data_mode} Mode )", #{title_mode}
        title_x=0.5,
        xaxis_title="Salinity ADJUSTED (PSU)",
        yaxis_title="Temperature ADJUSTED (°C)",
        plot_bgcolor='white',
        paper_bgcolor='white',
        xaxis = dict( 
            range=[smin, smax],
            showgrid=False, 
            gridcolor='lightgray',
            gridwidth=1, ),
        yaxis = dict ( 
            range=[tmin, tmax],
            showgrid=False, 
            gridcolor='lightgray',
            gridwidth=1, ),
    )


    #add current/made on date bottom left
    current_date= datetime.now().strftime("%Y-%m-%d")
    fig_temp_sal.add_annotation(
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
    first_date = prof_date_map[first_prof].strftime("%Y-%m-%d")
    last_prof = next(reversed(prof_date_map))
    last_date = prof_date_map[last_prof].strftime("%Y-%m-%d")


    #add logo
    logo = Image.open("/Users/madison.soden/Pictures/noaa_25_logo3.png")
    fig_temp_sal.add_layout_image(
        dict(
            source=logo,
            xref="paper", yref="paper",
            x=1, y=0.05, # x=0, y=1.05,
            opacity=0.5, 
            xanchor="right", yanchor="bottom",
            sizex=0.1, sizey=0.1,
            layer="above"
        )
    )



    return fig_temp_sal
    #fig_temp_sal.show()




