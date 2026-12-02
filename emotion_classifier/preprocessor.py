import pandas as pd
import re

from labels import LABEL2ID

class DataPreprocessor:
    def __init__(self, file_path):
        self.file_path = file_path
        self.dataframe = None
    
    def load(self):
        self.dataframe = pd.read_csv(self.file_path)
        return self.dataframe

    def process_data(self):
        self.dataframe['text'] = self.dataframe['text'].apply(self.clean_text)
        self.encode_labels()
        return self.dataframe
    
    def clean_text(self, text):
        text = str(text).lower()
        text = re.sub(r'[^\w\s]', '', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def encode_labels(self):
        self.dataframe['label'] = self.dataframe['label'].map(LABEL2ID)


if __name__ == "__main__":
    processor = DataPreprocessor("results/synthetic_emotions.csv")
    processor.load()
    processor.process_data()
    print(processor.dataframe.head())
    

        

    


    
