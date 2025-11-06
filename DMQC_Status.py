#!/usr/bin/env python
# coding: utf-8

# In[19]:


import numpy as np
import plotly.graph_objects as go

from plotly.subplots import make_subplots
from bgcargo_conversion_maps import *
from datetime import datetime
from PIL import Image


# ### DMQC Status: figure and subplot graphing functions


def get_subsample_prof_idx(temp_list, n):
    """
    Given a list and a number n of values to extract; this function with extract n
    evenly spaced values (inclusive of the first and last items on the list) and return it. 
    This is most often used for axis and lables, to determin an evenly spaced partition of an unknow number of profiles. 
    """
    idx = np.round(np.linspace(0, len(temp_list) - 1, n)).astype(int)
    return [temp_list[i] for i in idx]

def make_DMQC_STATUS_fig( float_map_inst, show_grid=True, ): #fix_N_PARAM=False
    """
    Begin making DMQC STATUS figure calls: 
    - make_subplots
    - add_Data_mode_sp(fig, float_map_inst)
    - add_positioning_system_sp(fig, float_map_inst)
    - add_prof_depth_sp(fig, float_map_inst)
    - add_param_QC_sp(fig, float_map_inst, PARAM, subplotNum)
    - update_layout_DMQC_STATUS( wmo , fig, float_map_inst, max_prof_depth, subplotNumList, num_rows)
    
    """
    #original arguments ref: wmo, 
    
    #making subplots
    num_rows = 3+len( float_map_inst['param_list'] )
    std_row_height = 1/num_rows
    row_heights_list = [ std_row_height] * num_rows
    #current_date= datetime.now().strftime("%d-%b-%Y")
    fig = make_subplots(rows=num_rows, cols=1,
                        #subplot_titles = ['Data Type (R/A/D)', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' '],
                        #specs=[[{}],[{}],[{}],[{}],[{}],[{}],[{}],[{}],[{}],[{}],[{}],[{}]], 
                        shared_xaxes=True, 
                        x_title=f"Cycle Number",
                        shared_yaxes=False, 
                        vertical_spacing=0.02,
                        row_heights=row_heights_list, 
                        print_grid=show_grid)
    add_Data_mode_sp(fig, float_map_inst)
    add_positioning_system_sp(fig, float_map_inst)
    max_prof_depth = add_profile_depth_sp(fig, float_map_inst)

    
    #make subplot#, paramlist zip
    subplotNumList = []
    for i in range(len( float_map_inst['param_list'] )):
        PARAM =  float_map_inst['param_list'][i]
        subplotNum = i+4
        subplotNumList.append( subplotNum)
        add_param_QC_sp( fig, float_map_inst, PARAM, subplotNum)
    
    update_layout_DMQC_STATUS( fig, float_map_inst, max_prof_depth, subplotNumList, num_rows)

    logo = Image.open("/Users/madison.soden/Pictures/noaa_25_logo3.png")
    fig.add_layout_image(
        dict(
            source=logo,
            xref="paper", yref="paper",
            x=0, y=1, # x=0, y=1.05,
            opacity=0.5, 
            xanchor="right", yanchor="bottom",
            sizex=0.1, sizey=0.1,
            layer="above"
        )
    )

    #print(wmo_str)
    fig.write_image(
        f"Pictures/DMQC Status/{float_map_inst['wmoID_str']}_DMQC_status.png",
        format="png",
        width=1000,
        height=800,
        scale=2
    )

    return fig




def add_Data_mode_sp(fig, float_map_inst, std_fig_width=1000):
    """ Add "Profile Data Mode" subplot to DMQC Status figure"""
    #data
    x_nprof = []
    y_dataType = []
    color_dataType = []
    for n_prof in float_map_inst['NPROF_list']:
        x_nprof.append(str(n_prof+1))
        y_dataType.append(" ")

        nprof_nparam_df = float_map_inst['NPROF_NPARAM_df']
        data_mode = nprof_nparam_df[nprof_nparam_df['N_PROF']==n_prof]['PARAMETER_DATA_MODE'] 
        data_mode = min( data_mode , key=lambda x: data_mode_rank_map.get(x, 99))
        
        data_mode = data_type_color_map.get(data_mode)
        if data_mode:
            color_dataType.append( data_mode)
        else: 
            color_dataType.append("#FFFFFF")
        
        #print(f'{n_prof}: {data_mode}')
    x_ticks = get_subsample_prof_idx(x_nprof, 7)
    fig.update_xaxes(
        tickmode='array',
        tickvals=x_ticks,
        ticktext=[str(x) for x in x_ticks],
        row='all', col=1
    )
    
    #figure
    fig.add_trace(go.Scatter(
                  x=x_nprof,
                  y=y_dataType,
                  mode='markers',
                  marker_symbol = "line-ns",
                  marker_color = color_dataType,
                  marker_line_color = color_dataType, 
                  marker_line_width=0.9*(std_fig_width-170)/len(float_map_inst['NPROF_list']),
                  marker_size=30,
                  orientation='h',
                  showlegend=False,
                  ), 
        row=1, 
        col=1)

    #fig.update_yaxes(title_text="Data Type (R/A/D)", row=1, col=1)
    "Data Type added"
    



def add_positioning_system_sp(fig, float_map_inst, std_fig_width=1000):    
    """add 'POSITIONING_SYSTEM' and 'POSITION_QC' to DMQC Status plot"""
    #data
    x1_nprof = []
    y1_positioning_system = []
    y1_position_qc= []
    color1_positioning_system = [] 
    color1_position_qc = [] 
    for n_prof in float_map_inst['NPROF_list']: 
        positioning_system = float_map_inst['NPROF_df']['POSITIONING_SYSTEM'][n_prof].rstrip() 
        position_qc = float_map_inst['NPROF_df']['POSITION_QC'][n_prof] 
        x1_nprof.append(str(n_prof+1))
        y1_positioning_system.append(" ")
        y1_position_qc.append("  ")

        
        color1_positioning_system.append( position_system_color_map.get(positioning_system, "#ff00f7"))
        color1_position_qc.append( position_qc_color_map.get(position_qc))
        
        #print(f'{n_prof}: {positioning_system }, {position_qc}')
    
    #figure
    fig.add_trace(go.Scatter(
                  x=x1_nprof,
                  y=y1_position_qc,
                  mode='markers',
                  marker_symbol = "line-ns",
                  marker_color = color1_position_qc , 
                  marker_line_color = color1_position_qc , 
                  marker_line_width=0.9*(std_fig_width-170)/len(float_map_inst['NPROF_list']), 
                  marker_size=15,
                  orientation='h',
                  showlegend=False,
                  ), 
        row=2, 
        col=1)
    fig.add_trace(go.Scatter(
                  x=x1_nprof,
                  y=y1_positioning_system,
                  mode='markers',
                  marker_symbol = "line-ns",
                  marker_color = color1_positioning_system, 
                  marker_line_color = color1_positioning_system, 
                  marker_line_width=0.9*(std_fig_width-170)/len(float_map_inst['NPROF_list']), 
                  marker_size=15,
                  orientation='h',
                  showlegend=False,
                  ), 
        row=2, 
        col=1)

    "POSITIONING_SYSTEM added"



def add_profile_depth_sp( fig, float_map_inst, std_fig_width=1000):
    """add ROFILE DEPTH barchart subplot to DMQC status figure """
    x2_nprof = []
    y2_depth= []
    color_depth = "#41AACE"
    for n_prof in float_map_inst['NPROF_list']: 
        x2_nprof.append(str(n_prof+1))
        nprof_nlevel_df = float_map_inst['NPROF_NLEVEL_df']
        depth_profile = nprof_nlevel_df[nprof_nlevel_df['N_PROF']==n_prof]["PRES_ADJUSTED"] 
        depth_profile= np.nanmax( depth_profile)
        y2_depth.append(depth_profile)
        #print( f'{n_prof+1}: {depth_profile}')

    max_prof_depth= np.max(y2_depth)
    
    fig.add_trace(  go.Bar(
                    x=x2_nprof,
                    y=y2_depth,
                    orientation='v', 
                    marker=dict(
                        color=color_depth,
                        line=dict(color=color_depth),
                        cornerradius="0%"),
                    showlegend=False), 
        row=3, 
        col=1)

    fig.update_yaxes(
        range=[max_prof_depth, 0],
        visible=False,
        row=3,
        col=1)

    #fig.update_traces(
        #width=0.2*(std_fig_width-170)/len(float_map_inst['NPROF_list']),
        #row=3,
        #col=1)
    "Profile Depth Added"
    return np.rint(max_prof_depth) #numpy round int, not a typo





def add_param_QC_sp(fig, float_map_inst, PARAM, subplotNum, std_fig_width=1000):  
    """#add 'PARAM' and 'PARAM_QC' as subplot on DMQC Status figure"""
    #data
    x3_nprof = []
    y3_placehodler1 = []
    y3_placehodler2 = []
    color3_profile_flag_QC = [] 
    color3_param_data_mode = [] 
    
    for n_prof in float_map_inst['NPROF_list']: 
        x3_nprof.append(str(n_prof+1))
        y3_placehodler1.append(" ")
        y3_placehodler2.append("  ")


        profile_flag_QC = float_map_inst['NPROF_df'][f'PROFILE_{PARAM}_QC'][n_prof] 
        
        profile_flag_QC = param_qc_color_map.get(profile_flag_QC)
        
        if profile_flag_QC:
            color3_profile_flag_QC.append( profile_flag_QC)
        else: 
            color3_profile_flag_QC.append("#FFFFFF")
        

        param_data_mode = float_map_inst["PDM_MAP"][PARAM][n_prof] 
        
        param_data_mode = data_type_color_map.get(param_data_mode)
        
        if param_data_mode:
            color3_param_data_mode.append( param_data_mode)
        else: 
            color3_param_data_mode.append("#FFFFFF")
    
    #figure
    fig.add_trace(go.Scatter(
                  x=x3_nprof,
                  y=y3_placehodler1,
                  mode='markers',
                  marker_symbol = "line-ns",
                  marker_color = color3_profile_flag_QC, 
                  marker_line_color = color3_profile_flag_QC, 
                  marker_line_width=0.9*(std_fig_width-170)/len(float_map_inst['NPROF_list']),
                  marker_size=15,
                  orientation='h',
                  showlegend=False,
                  ), 
        row=subplotNum, 
        col=1)
    fig.add_trace(go.Scatter(
                  x=x3_nprof,
                  y=y3_placehodler2,
                  mode='markers',
                  marker_symbol = "line-ns",
                  marker_color = color3_param_data_mode,
                  marker_line_color = color3_param_data_mode, 
                  marker_line_width=0.9*(std_fig_width-170)/len(float_map_inst['NPROF_list']),
                  marker_size=15,
                  orientation='h',
                  showlegend=False,
                  ), 
        row=subplotNum, 
        col=1)
    #print(f"{PARAM} QC and Mode added. SubPlot#: {subplotNum}")
    f"{PARAM} QC and Mode added"




def update_layout_DMQC_STATUS( fig, float_map_inst, max_prof_depth, subplotList, num_rows, std_fig_width=1000):
    """Update layout commands for formatting DMQC Status figure"""
    current_date= datetime.now().strftime("%d-%b-%Y")
    
    fig.update_xaxes(range=[-0.05*len(float_map_inst['NPROF_list']), len(float_map_inst['NPROF_list'])*1.05], 
                     dtick=len(float_map_inst['NPROF_list'])*.33)
    #data_type_y = sum(fig.layout[f"yaxis{1}"].domain ) / 2
    #pos_sys_y = sum(fig.layout[f"yaxis{2}"].domain ) / 2
    #print( f"Data Type y= {data_type_y}")
    #print( f"Postioning system y= {pos_sys_y}")
    fig.update_layout(
        autosize=False,
        height = 800,
        width=std_fig_width,
        bargap=0,
        bargroupgap=0,
        title=dict(
                text=f"WMOID { float_map_inst['wmoID_str']}",
                font=dict(color="#0091BE", size=24),
                x=0.5,  # center horizontally
                xanchor="center",
                yanchor="top"
            ),
        annotations=[
            dict(
                text='Data Type (R/A/D)',
                xref='paper', yref='paper',
                x= 0,  
                xanchor="right",
                y= 0.9, #sum(fig.layout[f"yaxis{1}"].domain ) / 2,
                yanchor="top",
                showarrow=False,
                textangle=0,
                font=dict(size=12)
            ),
            dict(
                text='Positioning System',
                xref='paper', yref='paper',
                x= 0,
                xanchor="right",
                y= sum(fig.layout[f"yaxis{2}"].domain ) / 2,
                yanchor="bottom",
                showarrow=False,
                textangle=0,
                font=dict(size=12)
            ),
            dict(
                text='Position QC',
                xref='paper', yref='paper',
                x= 0,
                xanchor="right",       
                y= sum(fig.layout[f"yaxis{2}"].domain ) / 2,
                yanchor="top",
                showarrow=False,
                textangle=0,
                font=dict(size=12)
            ),
            dict(
                text="Profile Depth",
                xref='paper', yref='paper',
                x= 0,
                xanchor="right",       
                y= sum(fig.layout[f"yaxis{3}"].domain ) / 2,
                yanchor="bottom",
                showarrow=False,
                textangle=0,
                font=dict(size=12) 
            ),
            dict(
                text= f"Max: ~{max_prof_depth:.0f} dbar",
                xref='paper', yref='paper',
                x= 0,
                xanchor="right",       
                y= sum(fig.layout[f"yaxis{3}"].domain ) / 2,
                yanchor="top",
                showarrow=False,
                textangle=0,
                font=dict(
                    size=12,
                    color='#41AACE') 
            ),
        ],
        plot_bgcolor='white',
        margin=dict(
            l=170,  
            r=20,
            t=100,
            b=80
            ),
        #shapes=[
        #    dict(
        #        type="line",
        #        x0=0-0.5, x1=0-0.5,
        #        y0=0, y1=1,
        #        xref="x", yref="paper", 
        #        line=dict(color="Grey", width=1, dash="dash")
        #    )
        #]
    )


    #add legend for Data Mode
    for data_mode, hex_color in label_data_type_color_map.items():
        fig.add_trace(go.Scatter(
                            x=[None],
                            y=[None],
                            mode='markers',
                            marker=dict(size=10, color=hex_color),
                            name=f"{data_mode}",
                            legendgroup="DataMode",
                            showlegend=True)
                     )
    fig.update_traces( legendgrouptitle_text = "Data Mode: ", selector=dict(legendgroup="DataMode")) 

    #add legend for Postion QC
    for qc_code, hex_color in label_qc_color_map.items():
        fig.add_trace(go.Scatter(
                            x=[None],
                            y=[None],
                            mode='markers',
                            marker=dict(size=10, color=hex_color),
                            name=f"{qc_code}",
                            legendgroup="PositioningSystemQC",
                            showlegend=True)
                     )
    fig.update_traces( legendgrouptitle_text = "Positioning System QC: ", selector=dict(legendgroup="PositioningSystemQC")) 

    
    #add legend for Profile Quality Flags
    for qc_code, hex_color in label_param_qc_color_map.items():
        fig.add_trace(go.Scatter(
                            x=[None],
                            y=[None],
                            mode='markers',
                            marker=dict(size=10, color=hex_color),
                            name=f"{qc_code}",
                            legendgroup="ProfileQualityFlag",
                            showlegend=True)
                     )
    fig.update_traces( legendgrouptitle_text = "Profile PARAM Grade: ", selector=dict(legendgroup="ProfileQualityFlag")) 

    
    #add legend for Position System
    #for qc_code, hex_color in position_system_color_map.items():
    #    fig.add_trace(go.Scatter(
    #                        x=[None],
    #                        y=[None],
    #                        mode='markers',
    #                        marker=dict(size=10, color=hex_color),
    #                        name=f"{qc_code}",
    #                        legendgroup="PositioningSystem",
    #                        showlegend=True)
    #                 )
    #fig.update_traces( legendgrouptitle_text = "Positioning System: ", selector=dict(legendgroup="PositioningSystem")) 
    
    
    #add subploat y axis labels (as annotations) 
    for PARAM, subplotidx in zip( float_map_inst['param_list'], subplotList):            
        tempPARAM = PARAM
        if (PARAM == "PH_IN_SITU_TOTAL"): tempPARAM = "PH"
        
        new_annotations=[
            dict(
                text= f"{tempPARAM} Data Mode",
                xref='paper', yref='paper',
                x= 0,
                xanchor="right",       
                y= sum(fig.layout[f"yaxis{subplotidx}"].domain ) / 2,
                yanchor="bottom",
                showarrow=False,
                textangle=0,
                font=dict(
                    size=12,) 
            ),
            dict(
                text= f"Profile {tempPARAM} QC",
                xref='paper', yref='paper',
                x= 0,
                xanchor="right",       
                y= sum(fig.layout[f"yaxis{subplotidx}"].domain ) / 2,
                yanchor="top",
                showarrow=False,
                textangle=0,
                font=dict(
                    size=12,) 
            ),
        ]
        fig.layout.annotations = list( fig.layout.annotations ) + new_annotations

        float_status = float_map_inst['activity_status']
        if float_status == "Active":
            status_color = "#147628"
            annotation_text = f"Status: {float_status}"
            
        elif float_status == "Inactive":
            status_color = "#FA0226" 
            annotation_text = f"Status: {float_status}"
            
        else:
            float_status, overdue_detail = float_status.split(' ', 1)
            status_color = "#E0A502"
            annotation_text = ( 
                f'<span style="font-size: 20px;">Status: {float_status}</span>'
                f'<span style="font-size: 14px; text-align: right;"><br>{overdue_detail}</span>'
            )
            #f'<span style="font-size: 20px;">Status: {float_status}</span>'
                #f'<span style="font-size: 14px;"><br>{overdue_detail}</span>' # Use <br> for a new line
        
        fig.add_annotation(
                text=annotation_text,#text=f"Status: {float_status}",
                xref="paper", yref="paper",
                x=1, y=1,
                xanchor="right", yanchor="top",
                showarrow=False,
                font=dict(
                    size=20,
                    color=status_color), #"#147628"),#"#147628"), ##FA0226"
                yshift = 60,
                xshift = 140,#70,
        )

        fig.add_annotation(
                text=f"Data Type (R/A/D)",
                xref='paper', yref='paper',
                x= 0,  
                xanchor="right",
                y= sum(fig.layout[f"yaxis{1}"].domain ) / 2,
                yanchor="middle",
                showarrow=False,
                textangle=0,
                font=dict(size=12)
        )

        #add current/made on date bottom left
        current_date= datetime.now().strftime("%Y-%m-%d") #%d-%b-%Y
        fig.add_annotation(
                text=f"Figure Created: {current_date}",
                xref="paper", yref="paper",
                x=0, y=0,
                xanchor="left", yanchor="top",
                showarrow=False,
                font=dict(size=12),
                xshift=-150, yshift=-60
        )
    prof_date_map = dict(zip(float_map_inst["NPROF_list"],float_map_inst["JULD_list"]))  
    #add first profile and last profile Date
    first_prof = next(iter(prof_date_map))
    first_date = prof_date_map[first_prof].strftime("%Y-%m-%d")
    last_prof = next(reversed(prof_date_map))
    last_date = prof_date_map[last_prof].strftime("%Y-%m-%d")
    fig.add_annotation(
            text=f"Cycle {first_prof+1}:  {first_date}",
            xref="paper", yref="paper",
            x=0, y=0,
            xanchor="left", yanchor="bottom",
            showarrow=False,
            font=dict(size=12),
            xshift=0, yshift=-50
    )
    fig.add_annotation(
            text=f"Cycle {last_prof+1}:  {last_date}",
            xref="paper", yref="paper",
            x=1, y=0,
            xanchor="right", yanchor="bottom",
            showarrow=False,
            font=dict(size=12),
            xshift=0, yshift=-50
    )

