# Import required libraries
import os
import pandas as pd
import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px

# Read the launch data into a pandas dataframe
DATA_FILE = "spacex_launch_dash.csv"
DATA_URL = ("https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
            "IBM-DS0321EN-SkillsNetwork/datasets/spacex_launch_dash.csv")
spacex_df = pd.read_csv(DATA_FILE if os.path.exists(DATA_FILE) else DATA_URL)
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()

# Create a dash application
app = dash.Dash(__name__)
app.title = 'SpaceX Launch Records Dashboard'

site_options = [{'label': 'All Sites', 'value': 'ALL'}] + [
    {'label': site, 'value': site} for site in spacex_df['Launch Site'].unique()
]

# Create an app layout
app.layout = html.Div(children=[
    html.H1('SpaceX Launch Records Dashboard',
            style={'textAlign': 'center', 'color': '#503D36', 'font-size': 40}),

    # TASK 1: Add a dropdown list to enable Launch Site selection
    dcc.Dropdown(id='site-dropdown',
                 options=site_options,
                 value='ALL',
                 placeholder='Select a Launch Site here',
                 searchable=True),
    html.Br(),

    # TASK 2: Add a pie chart to show the successful launches
    html.Div(dcc.Graph(id='success-pie-chart')),
    html.Br(),

    html.P('Payload range (Kg):'),
    # TASK 3: Add a slider to select payload range
    dcc.RangeSlider(id='payload-slider',
                    min=0, max=10000, step=1000,
                    marks={0: '0', 2500: '2500', 5000: '5000', 7500: '7500', 10000: '10000'},
                    value=[min_payload, max_payload]),

    # TASK 4: Add a scatter chart to show the correlation between payload and launch success
    html.Div(dcc.Graph(id='success-payload-scatter-chart')),
])


# TASK 2: Callback for `site-dropdown` as input, `success-pie-chart` as output
@app.callback(Output(component_id='success-pie-chart', component_property='figure'),
              Input(component_id='site-dropdown', component_property='value'))
def get_pie_chart(entered_site):
    if entered_site == 'ALL' or entered_site is None:
        return px.pie(spacex_df, values='class', names='Launch Site',
                      title='Total Success Launches By Site')
    site_df = spacex_df[spacex_df['Launch Site'] == entered_site]
    counts = site_df['class'].map({1: 'Success', 0: 'Failure'}).value_counts().reset_index()
    counts.columns = ['Outcome', 'Count']
    return px.pie(counts, values='Count', names='Outcome', color='Outcome',
                  color_discrete_map={'Success': '#00cc96', 'Failure': '#ef553b'},
                  title='Total Success Launches for site {}'.format(entered_site))


# TASK 4: Callback for `site-dropdown` and `payload-slider` as inputs,
# `success-payload-scatter-chart` as output
@app.callback(Output(component_id='success-payload-scatter-chart', component_property='figure'),
              [Input(component_id='site-dropdown', component_property='value'),
               Input(component_id='payload-slider', component_property='value')])
def get_scatter_chart(entered_site, payload_range):
    low, high = payload_range
    filtered_df = spacex_df[spacex_df['Payload Mass (kg)'].between(low, high)]
    if entered_site == 'ALL' or entered_site is None:
        title = 'Correlation between Payload and Success for all Sites'
    else:
        filtered_df = filtered_df[filtered_df['Launch Site'] == entered_site]
        title = 'Correlation between Payload and Success for site {}'.format(entered_site)
    return px.scatter(filtered_df, x='Payload Mass (kg)', y='class',
                      color='Booster Version Category', title=title)


# Run the app
if __name__ == '__main__':
    app.run(port=8050)
