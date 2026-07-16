import pandas as pd
import numpy as np
import plotly.express as px

EMOTIONS = ['Anxiety', 'Depression','Insomnia', 'OCD']


def load_data(path='results.csv'):
    results = pd.read_csv(path, parse_dates=['Timestamp'],
        usecols=['Timestamp', 'Age', 'Primary streaming service', 'Hours per day',
                 'Instrumentalist', 'While working', 'Composer', 'Fav genre',
                 'Exploratory', 'BPM'] + EMOTIONS)

    age_bins = [0, 12, 19, 60, 77]
    age_labels = ['Child', 'Teenager', 'Adult', 'Senior']
    results['AgeGroup'] = pd.cut(results['Age'], bins=age_bins, labels=age_labels, include_lowest=True)

    bpm_bins = [0, 60, 100, 140, 180, 1000]
    bpm_labels = ['Very slow', 'Slow', 'Regular', 'Fast', 'Very Fast']
    results['Favorite genre speed'] = pd.cut(results['BPM'], bins=bpm_bins,
                                             labels=bpm_labels, include_lowest=False)
    
    results['month'] = results['Timestamp'].dt.month_name()

    return results

#1.
def bar_agegroup_emotions(results):
    age_group_selfreport = results.groupby(['AgeGroup'], observed=True, as_index=False)[EMOTIONS].mean()

    long_results = pd.melt(age_group_selfreport, id_vars='AgeGroup',
                       value_vars=EMOTIONS, var_name='Emotion')

    fig = px.bar(
        data_frame = long_results,
        title='Average level of self-reported emotions by age group',
        x='AgeGroup',
        y='value',
        color='Emotion',
        barmode='group',
        text='value',
        labels={'value': 'Average level of self-reported emotion', 'AgeGroup': 'Age Group'},
    )
    fig.update_traces(texttemplate="%{text:.2f}")
    return fig

#2.
def bar_emotion_month(results):
    # Drop november's column, since n size is too small
    # results['month'].loc[results['month']=='November'].count() yields 4

    results.drop(results['month'].loc[results['month']=='November'].index, inplace=True)

    emotion_month = results.groupby('month', as_index=False, observed=True)[EMOTIONS].agg('mean')
    long_emotion_month = pd.melt(emotion_month, id_vars='month', value_vars=EMOTIONS, var_name='Emotion', value_name='mean')
    
    bar_emotion_month = px.bar(
    title='Average level of self-reported emotions in August, September and October',
    data_frame=long_emotion_month,
    x='Emotion',
    y='mean',
    facet_col='month',
    color='Emotion',
    text='mean',
    template='plotly_white',
    labels={'month': ' ', 'mean': 'Average level of self-reported emotion',
           'Emotion': ' '},
    category_orders={'month': ['August', 'September', 'October']},
    )

    bar_emotion_month.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))

    bar_emotion_month.update_traces(texttemplate=f"%{{text:.2f}}")

    return bar_emotion_month

#3.
def heatmap_genres_agegroup(results):
    genre_counts = results.groupby(["AgeGroup", "Fav genre"], observed=True).size().reset_index(name='count')

    pivot = genre_counts.pivot(index='Fav genre', columns='AgeGroup', values='count').fillna(0)

    heatmap_genre = px.imshow(
        pivot,
        title='Favorite genre by age group',
        labels=dict(x="Age Group", y="Favorite genre", color="Count"),
        aspect="auto",
        color_continuous_scale="Blues",
        text_auto=True,
    )
    return heatmap_genre

#4.
def bar_instrumentalist_emotions(results):
    inst_emotions = results.groupby('Instrumentalist', observed=True)[EMOTIONS].mean().reset_index()
    long_inst_emotions = pd.melt(inst_emotions, id_vars='Instrumentalist',
                             value_vars=EMOTIONS,
                             var_name='Emotion',
                             value_name='mean',
    )

    bar_inst_emotions = px.bar(
        data_frame=long_inst_emotions,
        title='Average level of self-reported emotions in instrumentalists and non-instrumentalists',
        x='Emotion',
        y='mean',
        color='Instrumentalist',
        barmode='group',
        text='mean',
        labels={
            'mean': 'Average level of self-reported emotion',
            'Emotion': '' 
        }
    )
    
    #Labels are too bright, line below doesn't work in streamlit?
    bar_inst_emotions.update_layout(font_color='black')
    bar_inst_emotions.update_traces(texttemplate=f"%{{text:.2f}}")

    return bar_inst_emotions

#5.
def bar_composer_emotions(results):
    comp_emotions = results.groupby('Composer', observed=True)[EMOTIONS].mean().reset_index()

    long_comp_emotions = pd.melt(comp_emotions, id_vars='Composer',
                                value_vars=EMOTIONS,
                                var_name='Emotion',
                                value_name='mean'
                                )

    bar_comp_emotions = px.bar(
        data_frame=long_comp_emotions,
        title='Average level of self-reported emotions in composers and non-composers',
        x='Emotion',
        y='mean',
        color='Composer',
        barmode='group',
        text='mean',
        labels={
            'mean': 'Average level of self-reported emotion',
            'Emotion': '' 
        }
    )

    bar_comp_emotions.update_traces(texttemplate=f"%{{text:.2f}}")

    return bar_comp_emotions

#6.
def bar_speed_emotions(results):
    # As 'Very slow' has a very small sample size, it shall be dropped for the auxiliary DataFrame to use.

    very_slow_indexes = results['Favorite genre speed'].loc[results['Favorite genre speed'] == 'Very slow'].index
    speed_emotions = results.drop(very_slow_indexes, inplace=False
        ).groupby('Favorite genre speed', observed=True, as_index=False)[EMOTIONS].mean()
    long_speed_emotions = pd.melt(speed_emotions, id_vars='Favorite genre speed',
                              value_vars=EMOTIONS,
                              var_name='Emotion',
                              value_name='mean',
                             )

    # And plotting

    bar_speed_emotions = px.bar(
        data_frame=long_speed_emotions,
        title='Average level of self-reported emotions for each favorite genre speed category',
        x='Emotion',
        y='mean',
        color='Favorite genre speed',
        color_discrete_sequence=["#90e0ef", "#00b4d8", "#0077b6", "#03045e"],
        barmode='group',
        #category_orders={'Favorite genre speed': ['Slow', 'Medium', 'Fast']},
        labels={'Favorite genre speed': ' ',
                'mean': 'Average self reported emotion',
            'Emotion': ' '},
        text='mean',
    )
    bar_speed_emotions.update_traces(texttemplate="%{text:.2f}")
    return bar_speed_emotions

#7.
def avg_and_median_listening(results):
    bar_hours = px.histogram(results,
                            title='Amount of respondants who listen to music x hours per day',
                            x="Hours per day",
                            labels={'count': 'Number of respondants'},
                            nbins=24
                            )
    bar_hours.update_traces(xbins=dict(start=0, end=24, size=1))
    bar_hours.update_xaxes(dtick=1)


    return bar_hours

#8.
def genre_emotion_means(results):
    genre_emotion_means = results.groupby("Fav genre", observed=True)[EMOTIONS].mean().round(2)

    styled = genre_emotion_means.style.highlight_max(color='lightgreen', axis=0)
    return styled

#9.
def bar_exploratory_emotions(results):
    exp_emotions = results.groupby('Exploratory')[EMOTIONS].mean().reset_index(names='Exploratory')

    long_exp_emotions = pd.melt(exp_emotions, id_vars='Exploratory', value_vars=EMOTIONS,
                           var_name='Emotion', value_name='mean')
    
    bar_exp_emotions = px.bar(
        data_frame=long_exp_emotions,
        title='Average levels of self-reported anxiety, depression, insomnia, or OCD for exploratory and non-exploratory respondants',
        x='Emotion',
        y='mean',
        text='mean',
        color='Exploratory',
        barmode='group',
        labels={'mean': 'Average levels of self-reported emotion',
            'emotion': ' '}
    )

    bar_exp_emotions.update_traces(texttemplate=f"%{{text:.2f}}")

    return bar_exp_emotions

#10.
def older_age_emotion_corr(results):
    corr_age = results[["Age"] + EMOTIONS].corr(method="spearman")["Age"].drop("Age").to_frame()
    return corr_age

def older_age_anxiety(results):
    older_age_anxiety = px.scatter(results, x="Age", y="Anxiety", trendline="ols")
    return older_age_anxiety

def older_age_depression(results):
    return px.scatter(results, x="Age", y="Depression", trendline="ols")

def older_age_insomnia(results):
    return px.scatter(results, x="Age", y="Insomnia", trendline="ols")

def older_age_ocd(results):
    return px.scatter(results, x="Age", y="OCD", trendline="ols")

#11.

def monthly_mean_emotions(results):
    month_order = ["January","February","March","April","May","June",
               "July","August","September","October","November","December"]

    results["month"] = pd.Categorical(results["month"], categories=month_order, ordered=True)

    monthly_mean = results.groupby("month", observed=True)[EMOTIONS].mean().sort_index()

    long_monthly_mean = pd.melt(monthly_mean.reset_index(), id_vars='month', value_vars=EMOTIONS,
                           var_name='Emotion', value_name='mean')
    
    line_monthly_mean = px.line(
        data_frame=long_monthly_mean,
        title='Mean level of self-reported anxiety, depression, insomnia, or OCD for each month',
        x='month',
        y='mean',
        color='Emotion',
        text='mean',

    )

    line_monthly_mean.update_traces(texttemplate=f"%{{text:.2f}}", textposition='top center')

    return line_monthly_mean

#12.
def box_age_emotions(results):
    long_age2 = results.melt(id_vars="AgeGroup", value_vars=EMOTIONS, var_name="Emotion", value_name="Score")
    box_age_emotions = px.box(
        long_age2,
        title='Distribution of the self-reported level of emotions expressed by each age group',
        x="AgeGroup",
        y="Score",
        color="Emotion",
        category_orders={'AgeGroup': ['Child', 'Teenager', 'Adult', 'Senior']},
        labels={'Score': 'Self-reported level of emotion',
            'AgeGroup': ''},
    )

    return box_age_emotions

#13
def bar_working_data(results):
    while_working_data = results.groupby('While working', as_index=False)[EMOTIONS].mean()
    long_working_data = pd.melt(while_working_data, id_vars='While working', value_vars=EMOTIONS,
                           var_name='Emotion', value_name='mean')
    bar_working_data = px.bar(
        data_frame=long_working_data,
        title="Average level of self-reported emotions of those who do and don't listen to music while working",
        x='While working',
        y='mean',
        color='While working',
        facet_col='Emotion',
        labels={'Emotion': '',
                'mean': 'Average level of self-reported emotion',
            },
        text='mean',
        
    )
    bar_working_data.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))

    bar_working_data.update_traces(texttemplate=f"%{{text:.2f}}", textposition='outside')

    return bar_working_data