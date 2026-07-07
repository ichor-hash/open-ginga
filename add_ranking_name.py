import pandas as pd

df = pd.read_csv('src/mapping/mappings/team_mapping.csv')
df['ranking_name'] = df['canonical_name']

mapping = {
    'China': 'China PR',
    'Iran': 'IR Iran',
    'United States': 'USA',
    'Ivory Coast': "Côte d'Ivoire",
    'North Korea': 'Korea DPR',
    'South Korea': 'Korea Republic',
    'East Germany': None,
    'West Germany': None,
    'Soviet Union': None,
    'Dutch East Indies': None
}

for k, v in mapping.items():
    df.loc[df['canonical_name'] == k, 'ranking_name'] = v

df.to_csv('src/mapping/mappings/team_mapping.csv', index=False)
