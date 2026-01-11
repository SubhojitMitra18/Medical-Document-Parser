import os
import pandas as pd
import re
from pdfminer.high_level import extract_text
import matplotlib.pyplot as plt
import seaborn as sns

# Function to extract fields from report
def extract_fields(text):
    fields = {
        'Patient ID': r'Patient ID:(.*?)\n',
        'Patient Name': r'Patient Name:(.*?)\n',
        'Age': r'Age:(.*?)\n',
        'Sex': r'Sex:(.*?)\n',
        'Referring Doctor': r'Referring Doctor:(.*?)\n',
        'Report Date': r'Report Date:(.*?)\n',
        'Exam Date': r'Exam Date:(.*?)\n',
        'EXAMINATION': r'EXAMINATION:(.*?)\n',
        'HISTORY': r'HISTORY:(.*?)\n',
        'TECHNIQUE': r'TECHNIQUE:(.*?)(?=\n[A-Z]+:)',
        'FINDINGS': r'FINDINGS:(.*?)(?=\n[A-Z]+:)',
        'IMPRESSION': r'IMPRESSION:(.*?)(?=\n[A-Z]+:|$)'
    }
    report_dict = {}
    for field, pattern in fields.items():
        match = re.search(pattern, text, re.DOTALL)
        report_dict[field] = match.group(1).strip() if match else "null"
    return report_dict

# Traverse through folders and read reports
reports = []
for folder in ['Dataset real']:
    for root, dirs, files in os.walk(folder):
        for file in files:
            if file.lower().endswith('.pdf'):
                text = extract_text(os.path.join(root, file))
                report_dict = extract_fields(text)
                reports.append(report_dict)

# Creating dataframe
df = pd.DataFrame(reports)

# Splitting 'Age' and 'Sex' into two separate fields if combined
if 'Age' in df.columns and 'Sex' not in df.columns:
    df[['Age', 'Sex']] = df['Age'].str.split(' ', 1, expand=True)



# Putting N/A in blank cells
df.fillna('N/A', inplace=True)
for column in df.columns:
    for index,cell_value in enumerate(df[column]):
        if len(str(cell_value))==0:
            df.at[index,column]='N/A'

df['Age'] = df['Age'].str.split('Y').str[0] + 'Y'

# Saving the file in .csv format, generating report
df.to_csv('final_report.csv', index=False)
gender_counts = df['Sex'].value_counts()

# Create a bar chart for gender based visualization
sns.barplot(x=gender_counts.index, y=gender_counts.values, alpha=0.8)
plt.title('Gender Distribution')
plt.ylabel('Number of Occurrences', fontsize=12)
plt.xlabel('Gender', fontsize=12)
plt.show()