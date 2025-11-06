import plotly
import plotly.express as px
from plotly.colors import sample_colorscale

def get_color_scale_rgb( max_profile_num, color_scale="rainbow"):
    """
    Generate discrete color scale given a max profile number. Returns a list of rgb tumpels 07/23/25 M.S. 
    Not sure what "colortype='hex' is doing, if anything.
    """
    positions = [i / (max_profile_num - 1) for i in range(max_profile_num)]
    colors = px.colors.sample_colorscale( "rainbow", positions, colortype='hex')
    return colors[::-1] #colors for non reverse scale

def rgb_to_hex(rgb):
    """
    Converts rgb tuple to hexidecimal values
    """
    return '#{:02x}{:02x}{:02x}'.format(
        int(rgb[0]*255),
        int(rgb[1]*255),
        int(rgb[2]*255)
    )

def rgb_to_plotly_colorscale(rgb_color_list):
    """
    Formats list of rgb tuples into a list of [ cycle number, plotly formatted rgb string] tuples
    """
    n = len(rgb_color_list) - 1
    colorscale = []
    min_alpha = 0.2
    max_alpha = 1
    for i, (r, g, b) in enumerate(rgb_color_list):
        pos = i / n
        pos = min_alpha + pos * (max_alpha - min_alpha) 
        rgb_str = f'rgb({int(r*255)}, {int(g*255)}, {int(b*255)})'
        colorscale.append([pos, rgb_str])
    return colorscale

