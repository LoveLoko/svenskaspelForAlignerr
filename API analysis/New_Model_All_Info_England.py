from helper_whoscoared import fetch_with_retry
from helper_misc import returnValidName, returnValidNameFS, clean_team_name, save_match_team, save_teams
from helper_footystats import fetch_with_retry_FS, scrape_england_fs
import datetime


def main():
    current_year = datetime.datetime.now().year
    week_number = datetime.datetime.now().isocalendar()[1]

    #input country
    country = 'Finland'
    league = 'Veikkausliiga'
    
    links_fs = {
        'England':{
            'Premier League': 'https://footystats.org/england/premier-league',
            'Championship': 'https://footystats.org/england/championship',
            'League One': 'https://footystats.org/england/efl-league-one',
            'League Two': 'https://footystats.org/england/efl-league-two'
            },
        'Norway':{
            'Eliteserien' : 'https://footystats.org/norway/eliteserien',
            '1st Division' : 'https://footystats.org/norway/first-division'},
        'Sweden':{
            'Superettan' : 'https://footystats.org/sweden/superettan',
            'Allsvenskan' : 'https://footystats.org/sweden/allsvenskan',
            'Ettan North' : 'https://footystats.org/sweden/ettan-north',
            'Ettan South' : 'https://footystats.org/sweden/ettan-south'},
        'Finland':{
            'Veikkausliiga' : 'https://footystats.org/finland/veikkausliiga'},
        'Iceland':{
            'Úrvalsdeild' : 'https://footystats.org/iceland/urvalsdeild'},
        'Ireland':{
            'Premier Division' : 'https://footystats.org/republic-of-ireland/premier-division'},
    }
    print (links_fs[country][league])
    output_path = fr"C:\myRepo\svenskaspelForAlignerr\League_Info\{current_year}\Week{week_number}\Snap_{league}.json"

    teams = scrape_england_fs(links_fs[country][league])

    # clean team name
    teams_clean = [clean_team_name(name) for name in teams]

    for team in teams_clean:

        team = returnValidNameFS(team, country)

        print("\nProcessing team:")
        print(f"{team}")

        data_FS = fetch_with_retry_FS(team, links_fs[country][league], "Overall", False)
        if (country == 'England'):
            team = returnValidName(team, country)
            data_WS = fetch_with_retry(team, league, "Overall")
            save_match_team(data_WS, data_FS, output_path)
        #print("\nEnd result:",f"{team}", "and", f"{data_FS}")
        
        else:
            save_teams(team,data_FS,output_path)


if __name__ == "__main__":
    main()