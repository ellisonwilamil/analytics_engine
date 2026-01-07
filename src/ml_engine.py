# import numpy as np
# import pandas as pd
# from scipy.fft import rfft, rfftfreq
# from sklearn.model_selection import train_test_split
# from sklearn.tree import DecisionTreeClassifier
# from sklearn.svm import SVC
# from sklearn.multiclass import OneVsOneClassifier
# from sklearn.preprocessing import StandardScaler
# from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

# class MLEngine:
#     def __init__(self):
#         self.FS = 20000  # Frequência de amostragem fixa da bancada
#         self.N_POINTS = 80000 # 4 segundos de sinal

#     def extract_harmonics(self, row):
#         """
#         Réplica da Metodologia: Extrai apenas as 6 amplitudes específicas.
#         Frequências alvo: 0.5x, 1.0x, 1.5x, 3.0x, 5.0x, 7.0x da fundamental.
#         """
#         sinal = np.array(row['dados_sinal'])
        
#         # Tenta converter a frequência (ex: '10' -> 10.0, '7-5' -> 7.5)
#         try:
#             f_str = str(row['frequencia']).replace('-', '.')
#             f1 = float(f_str)
#         except:
#             f1 = 10.0 # Fallback se der erro
            
#         # Calcula FFT
#         yf = np.abs(rfft(sinal))
#         xf = rfftfreq(self.N_POINTS, 1 / self.FS)
        
#         # Lista de multiplicadores do TCC
#         multipliers = [0.5, 1.0, 1.5, 3.0, 5.0, 7.0]
#         features = []
        
#         for m in multipliers:
#             target_freq = m * f1
#             # Encontra o índice da frequência mais próxima no vetor da FFT
#             idx = (np.abs(xf - target_freq)).argmin()
#             # Pega a amplitude (magnitude) nesse índice
#             features.append(yf[idx])
            
#         return features

#     def train_supervised(self, df, model_config):
#         print(" -> Iniciando Feature Engineering (Extração de Harmônicos)...")
        
#         # 1. Aplica a extração linha a linha
#         # O resultado será uma matriz onde cada linha tem apenas 6 colunas (as 6 features)
#         X = df.apply(self.extract_harmonics, axis=1, result_type='expand').values
        
#         # Cria target composto (Ex: estatico (n1))
#         y = df['tipo_falha'] + " (" + df['severidade'] + ")"
        
#         # 2. Split Treino/Teste (5/6 para treino conforme TCC, aprox 17% teste)
#         X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.17, random_state=42)
        
#         # 3. Seleção do Modelo (Réplica do TCC)
#         model_type = model_config['model']['type']
        
#         if model_type == "DTC (Árvore de Decisão)":
#             # O TCC cita critério Gini como melhor
#             clf = DecisionTreeClassifier(criterion='gini', random_state=42)
            
#         elif model_type == "SVM (Polinomial)":
#             # O TCC cita Kernel Polinomial
#             degree = int(model_config['model']['params'].get('degree', 3))
#             clf = SVC(kernel='poly', degree=degree, probability=True)
            
#         elif model_type == "OvO (One-vs-One)":
#             # OvO usando SVM linear ou rbf como base
#             base_estimator = SVC(kernel='rbf')
#             clf = OneVsOneClassifier(base_estimator)
            
#         else:
#             # Fallback para Random Forest (Moderno)
#             clf = DecisionTreeClassifier() 

#         # 4. Treinamento
#         print(f" -> Treinando {model_type} com {len(X_train)} amostras...")
#         clf.fit(X_train, y_train)
        
#         # 5. Avaliação
#         y_pred = clf.predict(X_test)
        
#         return {
#             "accuracy": accuracy_score(y_test, y_pred),
#             "report": classification_report(y_test, y_pred, output_dict=True),
#             "confusion_matrix": confusion_matrix(y_test, y_pred),
#             "classes": clf.classes_
#         }

import numpy as np
import pandas as pd
from scipy.fft import rfft, rfftfreq
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.multiclass import OneVsOneClassifier
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

class MLEngine:
    def __init__(self):
        self.FS = 20000  # Frequência de amostragem fixa da bancada
        self.N_POINTS = 80000 # 4 segundos de sinal

    def extract_harmonics(self, row):
        """
        Réplica da Metodologia do TCC: 
        Extrai apenas 6 amplitudes específicas (harmônicos).
        Frequências alvo: 0.5x, 1.0x, 1.5x, 3.0x, 5.0x, 7.0x da fundamental.
        """
        sinal = np.array(row['dados_sinal'])
        
        # Tenta recuperar a frequência de operação do banco
        # Se não tiver, assume 10Hz (padrão mais comum) ou tenta converter string
        try:
            val = row.get('frequencia', 10.0)
            if isinstance(val, str):
                val = val.replace('-', '.')
            f1 = float(val)
        except:
            f1 = 10.0 
            
        # Calcula FFT (Transformada de Fourier)
        yf = np.abs(rfft(sinal))
        xf = rfftfreq(self.N_POINTS, 1 / self.FS)
        
        # Lista de multiplicadores exatos do TCC
        multipliers = [0.5, 1.0, 1.5, 3.0, 5.0, 7.0]
        features = []
        
        for m in multipliers:
            target_freq = m * f1
            # Encontra o índice da frequência mais próxima no vetor da FFT
            idx = (np.abs(xf - target_freq)).argmin()
            # Pega a amplitude (magnitude) nesse índice
            features.append(yf[idx])
            
        return features

    def train_supervised(self, df, model_config):
        print(" -> Iniciando Feature Engineering (Extração de Harmônicos)...")
        
        # 1. Aplica a extração linha a linha
        # X vira uma matriz onde cada linha tem apenas 6 colunas (as features)
        X = df.apply(self.extract_harmonics, axis=1, result_type='expand').values
        
        # Cria target (rótulo) composto (Ex: estatico (n1))
        y = df['tipo_falha'] + " (" + df['severidade'] + ")"
        
        # 2. Split Treino/Teste (padrão 30% para teste)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
        
        # 3. Normalização (Importante para SVM)
        if model_config.get('preprocessing', {}).get('normalize', True):
            scaler = StandardScaler()
            X_train = scaler.fit_transform(X_train)
            X_test = scaler.transform(X_test)

        # 4. Seleção do Modelo
        model_type = model_config['model']['type']
        params = model_config['model']['params']
        
        if "DTC" in model_type:
            # Árvore de Decisão (Baseline TCC)
            clf = DecisionTreeClassifier(criterion='gini', random_state=42)
            
        elif "SVM" in model_type:
            # SVM Polinomial (Baseline TCC)
            degree = int(params.get('degree', 3))
            clf = SVC(kernel='poly', degree=degree, probability=True)
            
        elif "OvO" in model_type:
            # One-vs-One (Baseline TCC)
            base_estimator = SVC(kernel='rbf')
            clf = OneVsOneClassifier(base_estimator)
            
        else:
            # Fallback
            clf = DecisionTreeClassifier() 

        # 5. Treinamento
        print(f" -> Treinando {model_type}...")
        clf.fit(X_train, y_train)
        
        # 6. Avaliação
        y_pred = clf.predict(X_test)
        
        return {
            "accuracy": accuracy_score(y_test, y_pred),
            "report": classification_report(y_test, y_pred, output_dict=True),
            "confusion_matrix": confusion_matrix(y_test, y_pred),
            "classes": clf.classes_,
            "y_test": y_test  # Necessário para o Dashboard contar amostras
        }

    def run_clustering(self, df, model_config):
        """
        Roda K-Means (Não Supervisionado) usando as mesmas 6 features do TCC.
        Essa função estava faltando e causava o erro no Dashboard.
        """
        print(" -> Extraindo features para Clusterização...")
        
        # 1. Usa a MESMA extração de 6 harmônicos (Reaproveitamento)
        X = df.apply(self.extract_harmonics, axis=1, result_type='expand').values
        
        # 2. Normalização (Mandatória para K-Means)
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # 3. Configura e Roda K-Means
        n_clusters = int(model_config['model']['params'].get('n_clusters', 3))
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init='auto')
        
        labels = kmeans.fit_predict(X_scaled)
        
        return {
            "labels": labels,
            "inertia": kmeans.inertia_,
            # Retornamos os dados (6 dimensões) para o dashboard plotar (ele pega as 2 primeiras)
            "X_pca": X_scaled 
        }