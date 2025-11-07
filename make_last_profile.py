#!/usr/bin/env python
# coding: utf-8

from datetime import datetime
from plotly.subplots import make_subplots
import plotly.graph_objects as go
from plotly.offline import plot
from PIL import Image


def make_latest_profile_fig( float_map_inst, color_scheme, PARAM_list=['TEMP', 'PSAL', 'DOXY', 'PH_IN_SITU_TOTAL', 'NITRATE', 'CHLA', 'BBP700']):
    
    wmo = float_map_inst['wmoID_str']
    PARAM_list=['PRES', 'TEMP', 'PSAL', 'DOXY', 'PH_IN_SITU_TOTAL', 'NITRATE', 'CHLA', 'BBP700']
    last_params = {}
    last_prof = float_map_inst['NPROF_list'][-1] +1
    last_date = float_map_inst['JULD_list'][-1:][0].strftime('%Y-%m-%d %H:%M')
    current_date = datetime.now().strftime('%Y-%m-%d %H:%M')
    PRES_ADJUSTED_values = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")['PRES_ADJUSTED'].apply(lambda x: x.to_numpy())
    PRES_ADJUSTED_values = list(PRES_ADJUSTED_values[-1:])
    PRES_ADJUSTED_values = PRES_ADJUSTED_values[0]
    
    for p in PARAM_list:
        PARAM_values = float_map_inst["NPROF_NLEVEL_df"].groupby("N_PROF")[f'{p}'].apply(lambda x: x.to_numpy())
        PARAM_values = list(PARAM_values[-1:])
        last_params[p] = PARAM_values[0]
        
    #making subplots
    num_cols = 6
    std_col_width = 1/num_cols
    col_widths_list = [ std_col_width ] * num_cols
    row_titles = ["Pressure (dbar)", "Pressure (dbar)"]
    col_titles_top = ['Temperature (°C)',  'Dissolved Oxygen (umol/kg")',  'Nitrate (umol/kg)', 'Chlorophyll a (mg/m3)']
    col_titles_bottom = ['Salinity (psu)', 'pH (total scale)', 'Nitrate (umol/kg)', 'BBP700 (1/m) x 10-4']


    fig = make_subplots(rows=1, cols=num_cols,
                        shared_xaxes=False, 
                        shared_yaxes=True, 
                        horizontal_spacing=0.01,
                        vertical_spacing=0.05, 
                        print_grid=False,
                        )
    

    
    fig.add_trace(go.Scatter(
            x=last_params["TEMP"],
            y=PRES_ADJUSTED_values,
            mode='lines',
            line=dict(
                color="#FF7E12",
                width=2 ),
            showlegend=False,
            connectgaps=True,
            name = "TEMP"
        ), 
        row=1, 
        col=1)

    fig.add_trace(go.Scatter(
            x=last_params["DOXY"],
            y=PRES_ADJUSTED_values,
            mode='lines',
            line=dict(
                color="#AD1919",
                width=2 ),
            showlegend=False,
            connectgaps=True,
            name = "DOXY",
            xaxis = 'x2'
        ), 
        row=1, 
        col=2)

    fig.add_trace(go.Scatter(
            x=last_params['NITRATE'],
            y=PRES_ADJUSTED_values,
            mode='lines',
            line=dict(
                color="#FC1917",
                width=2 ),
            showlegend=False,
            connectgaps=True,
            name = 'NITRATE',
            xaxis = 'x3'
        ), 
        row=1, 
        col=3)

    fig.add_trace(go.Scatter(
            x=last_params["PH_IN_SITU_TOTAL"],
            y=PRES_ADJUSTED_values,
            mode='lines',
            line=dict(
                color="#3F41B7",
                width=1 ),
            showlegend=False,
            connectgaps=True,
            xaxis='x4',
            name = "PH_IN_SITU_TOTAL"
            ), 
        row=1, col=4
    ) 

    fig.add_trace(go.Scatter(
            x=last_params['CHLA'],
            y=PRES_ADJUSTED_values,
            mode='lines',
            line=dict(
                color="#429044",
                width=2 ),
            showlegend=False,
            connectgaps=True,
            name = 'CHLA',
            xaxis = 'x5'
        ), 
        row=1, 
        col=5)

    fig.add_trace(go.Scatter(
            x=last_params["BBP700"],
            y=PRES_ADJUSTED_values,
            mode='lines',
            line=dict(
                color="#1882FE",
                width=1 ),
            showlegend=False,
            connectgaps=True,
            xaxis='x6',
            name = "BBP700"
        ),
        row=1, col=6
    )

    
    fig.update_layout(
        xaxis=dict(
            title=dict( 
                text=col_titles_top[0],
                font=dict(color="#FF7E12") 
            ),
            tickfont=dict(color="#FF7E12"),
            side='top'
        ),
        xaxis2=dict(
            title=dict( 
                text=col_titles_top[1],
                font=dict(color="#AD1919") 
            ),
            tickfont=dict(color="#AD1919"),
            side='bottom'
        ),
        xaxis3=dict(
            title=dict( 
                text=col_titles_top[2],
                font=dict(color="#FC1917") 
            ),
            tickfont=dict(color="#FC1917"),
            side='bottom'
        ),
        xaxis4=dict(
            side='bottom', 
            showline=True,
            title=dict(text=col_titles_bottom[1], 
                       font=dict(color="#3F41B7")),
            tickfont=dict(color="#3F41B7"),
        ),
        xaxis5=dict(
            title=dict( 
                text=col_titles_top[3],
                font=dict(color="#429044") 
            ),
            tickfont=dict(color="#429044"),
            side='bottom'
        ),
        xaxis6=dict(
            side='bottom',
            showline=True,
            title=dict(text=col_titles_bottom[3],
                       font=dict(color="#1882FE")),
            tickfont=dict(color="#1882FE"),
        ),
        xaxis7=dict(
            overlaying='x', 
            anchor =  'y',
            side='bottom', 
            showline=True,
            title=dict(text=col_titles_bottom[0], 
                       font=dict(color="#1882FE")),
            tickfont=dict(color="#1882FE"),
        )
    )

    fig.add_trace(go.Scatter(
            x=last_params["PSAL"],
            y=PRES_ADJUSTED_values,
            mode='lines',
            line=dict(
                color="#1882FE",
                width=1 ),
            showlegend=False,
            connectgaps=True,
            xaxis='x7',
            name = "PSAL"
        ), 
        #row = 1, col = 1
    )

    fig.update_yaxes(
        showticklabels=True, 
        side='right',
        col=6, 
        row=1)
    fig.update_yaxes(autorange='reversed')

    fig.update_layout(
        hovermode='y unified',
        hoversubplots='axis', 
        modebar={'orientation': 'v'}, 
        margin=dict( t=150 , pad=5),
        title = {
            'xanchor': 'center', 
            'x': 0.5,
            'font': { 'size': 24},
            'text': f"Latest Profile WMO# {wmo}"
        },
        height=800, 
        width=1600, 
    )

    current_date= datetime.now().strftime("%Y-%m-%d")
    fig.add_annotation(
            text=f"Figure Created: {current_date}",
            xref="paper", yref="paper",
            x=0, y=0,
            xanchor="left", yanchor="top",
            showarrow=False,
            font=dict(size=15),
            xshift=-50, yshift=-60
    )
    fig.add_annotation(
           text=f"Latest Profile {last_prof }",
           xref="paper", yref="paper",
           x=0, y=1.2,
           xanchor="left", yanchor="bottom",
           showarrow=False,
           font=dict(size=15),
           xshift=0, yshift=0
   )    
    fig.add_annotation(
           text=f"Profile Date: {last_date}",
           xref="paper", yref="paper",
           x=0, y=1.2,
           xanchor="left", yanchor="bottom",
           showarrow=False,
           font=dict(size=15),
           xshift=0, yshift=-20
   )


    logo = Image.open("/Users/madison.soden/Pictures/noaa_25_logo3.png")
    fig.add_layout_image(
        dict(
            source=logo,
            xref="paper", yref="paper",
            x=1, y=1.05,
            opacity=0.5, 
            xanchor="right", yanchor="bottom",
            sizex=0.15, sizey=0.15,
            layer="above"
        )
    )
    return fig
    #fig.show()
    #plot( fig, 
    #    auto_open=True, 
    #    filename='foo.html' 
    #)





