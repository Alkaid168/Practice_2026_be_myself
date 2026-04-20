import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.model_selection import train_test_split

# 模拟数据
df = pd.DataFrame({
    'Sex': ['male', 'female', 'female', 'male', 'male', 'female'],
    'Age': [22, 38, 26, 35, np.nan, 19], # 有空值
    'SibSp': [1, 1, 0, 0, 0, 2],
    'Parch': [0, 0, 0, 0, 0, 1],
    'Survived': [0, 1, 1, 0, 0, 1] # 这是我们要预测的 Label (y)
})

df['Sex'] = df['Sex'].map({'male':0, 'female':1})
df['Age'] = df['Age'].fillna(df['Age'].median())
df['IsAlone'] = df.apply(lambda row:int(row['SibSp'] + row['Parch'] == 0), axis=1)
X = df.drop("Survived", axis=1)
y = df["Survived"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
y_train = y_train.values.reshape(-1, 1)
y_test = y_test.values.reshape(-1, 1)
X_train = torch.tensor(X_train.values, dtype=torch.float32)
X_test = torch.tensor(X_test.values, dtype=torch.float32)
y_train = torch.tensor(y_train, dtype=torch.float32)
y_test = torch.tensor(y_test, dtype=torch.float32)

class TitanicNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.hidden = nn.Linear(5, 10)
        self.relu = nn.ReLU()
        self.output = nn.Linear(10, 1)
    
    def forward(self, x):
        x = self.hidden(x)
        x = self.relu(x)
        x = self.output(x)
        return x

model = TitanicNet()
criterion = nn.BCEWithLogitsLoss()
optimizer = optim.Adam(model.parameters(), lr = 0.01)

max_epochs = 1000
for epoch in range(max_epochs):
    y_pred = model(X_train)
    loss = criterion(y_pred, y_train)

    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    if epoch % 100 == 0:
        print(f"Epoch {epoch} : {loss.item():.4f}")

model.eval()

with torch.no_grad():
    test_logits = model(X_test)
    y_pred = (torch.sigmoid(test_logits) > 0.5).float()
    correct = (y_pred == y_test).sum().item()
    print(f"准确率：{correct/y_pred.shape[0]}")