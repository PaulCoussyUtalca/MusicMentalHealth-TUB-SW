"""
@author: Paul Coussy
"""
import streamlit as st
from analysis_functions import *

st.set_page_config(layout="wide")

results = st.cache_data(load_data)()

st.title("Music & Mental Health Survey")

question = st.selectbox("Select a question", [
    "1. What does each age group feel the most on average?",
    "2. What was the average self-reported emotion in each month?",
    "3. What genres did each age group listen to the most?",
    "4. Did instrumentalists feel more self-reported anxiety, depression, insomnia, or OCD?",
    "5. Did composers feel more self-reported anxiety, depression, insomnia, or OCD?",
    "6. Does the BPM of their favorite genre correlate to stronger feelings?",
    "7. Average and median listening hours per day.",
    "8. What favorite genre has the highest rate of self-reported anxiety, depression, insomnia, or OCD?",
    "9. Does being exploratory correlate to a lesser self-reported anxiety, depression, insomnia, or OCD?",
    "10. Does an older age correlate to a higher level of self-reported anxiety, depression, insomnia, or OCD?",
    "11. How much did the mean level of self-reported anxiety, depression, insomnia, or OCD change between months?",
    "12. What level of self-reported anxiety, depression, insomnia, or OCD is reported by different age groups?",
    "13. Does listening to music while working leads to lesser levels of anxiety?"
])

if question.startswith("1."):
    fig = bar_agegroup_emotions(results)
    st.plotly_chart(fig, width='stretch')
    st.write('All age groups feel Anxiety the most on average.')
elif question.startswith("2."):
    fig = bar_emotion_month(results)
    st.plotly_chart(fig, width='stretch')
elif question.startswith("3. "):
    fig = heatmap_genres_agegroup(results)
    st.write("""
*Age groups are as follows:
             Child[0;12), Teen[12; 20), Adult[20; 60), Senior[60; 75)*""")
    st.plotly_chart(fig, width='stretch')
    st.write(
        """
        - Children listened to Classical Music the most
        - Teenagers listened to Pop and Rock the most
        - Adults listened to Rock, Pop and Metal the most
        - Seniors listened to Rock the most
        """
    )

elif question.startswith("4. "):
    fig = bar_instrumentalist_emotions(results)
    st.plotly_chart(fig, width='stretch')
    st.write("**Instrumentalists do present a slight increase in average self-reported emotions**")

elif question.startswith("5. "):
    fig = bar_composer_emotions(results)
    st.plotly_chart(fig, width='stretch')
    st.write("**Composers do present a slight increase in average self-reported emotions, most notably on Insomnia**")

elif question.startswith("6. "):
    fig = bar_speed_emotions(results)
    st.plotly_chart(fig, width="stretch")
    st.write("**Looking at the barplots, there's no clear correlation between a faster tempo and stronger self-reported emotions for any but Anxiety**")

elif question.startswith("7. "):
    mean_hours = results["Hours per day"].mean()
    median_hours = results["Hours per day"].median()

    st.write(f"Average listening hours per day (rounded to 2 decimal points): {round(mean_hours, 2)}")
    st.write(f"Median listening hours per day (rounded to 2 decimal points): {round(median_hours, 2)}")
    fig = avg_and_median_listening(results)
    st.plotly_chart(fig, width='stretch')

elif question.startswith("8. "):
    fig = genre_emotion_means(results)
    st.dataframe(fig, width='stretch')

elif question.startswith("9. "):
    fig = bar_exploratory_emotions(results)
    st.plotly_chart(fig, width='stretch')

elif question.startswith("10. "):
    st.write('### Spearman correlation matrix between the age in years and the average level of self reported emotion')
    fig = older_age_emotion_corr(results)
    st.dataframe(fig)
    st.write('Insomnia presents the largest positive correlation, but it is too small to affirm there is any real correlation' \
    ' between age and higher levels of it.')
    st.write('We can also check the scatterplots of each relationship.')

    st.write('### Select a scatterplot to show:')
    select_scatter = st.selectbox(' ', [
        "1. Age vs average anxiety levels.",
        "2. Age vs average depression levels.",
        "3. Age vs average insomnia levels.",
        "4. Age vs average OCD levels."
    ])

    if select_scatter.startswith("1. "):
        fig2 = older_age_anxiety(results)
        st.plotly_chart(fig2)
    elif select_scatter.startswith("2. "):
        fig2 = older_age_depression(results)
        st.plotly_chart(fig2)
    elif select_scatter.startswith("3. "):
        fig2 = older_age_insomnia(results)
        st.plotly_chart(fig2)
    elif select_scatter.startswith("4. "):
        fig2 = older_age_ocd(results)
        st.plotly_chart(fig2)
    else:
        st.write("This scatterplot is not yet implemented.")

elif question.startswith("11. "):
    fig = monthly_mean_emotions(results)
    st.plotly_chart(fig, width='stretch')
    st.write("**We can see from the line plot, that the average level of self-reported emotions dipped from August to September,"
    " and rose again on October, reaching a peak before dropping to a minimum on November.**")

elif question.startswith("12. "):
    fig = box_age_emotions(results)
    st.plotly_chart(fig, width='stretch')

elif question.startswith("13. "):
    fig = bar_working_data(results)
    st.plotly_chart(fig, width='stretch')

else:
    st.write("This question is not yet implemented.")