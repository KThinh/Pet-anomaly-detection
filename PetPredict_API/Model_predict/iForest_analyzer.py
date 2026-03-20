import joblib
import pandas as pd
import shap
import os
import __main__

class PetHealthPredictor:
    def __init__(self, model, feature_names):
        self.model = model
        self.feature_names = [f for f in feature_names if f != 'temp_labels']
        self.explainer = shap.TreeExplainer(self.model)

    def _preprocess(self, input_dict):
        df = pd.DataFrame([input_dict])
        df = df.reindex(columns=self.feature_names, fill_value=0)
        return df

    def predict(self, input_dict):
        X_processed = self._preprocess(input_dict)
        pred_raw = self.model.predict(X_processed)[0]
        prediction_label = 1 if pred_raw == -1 else 0

        shap_values = self.explainer(X_processed)
        shap_series = pd.Series(shap_values[0].values, index=self.feature_names)

        if pred_raw == -1:
            sorted_features = shap_series.sort_values(ascending=True)
        else:
            sorted_features = shap_series.sort_values(ascending=False)

        all_reasons_list = [{"feature": k, "shap_value": round(float(v), 4)} for k, v in sorted_features.items()]

        return {
            "prediction": prediction_label,
            "reasons": all_reasons_list
        }

class PetHealthTimeAnalyzer:
    def __init__(self, ai_predictor):
        self.predictor = ai_predictor
        self.habit_cols = ['Morning_Eating', 'Noon_Eating', 'Evening_Eating',
                           'Drinking', 'Activity', 'Sleep', 'Interaction_Level']

    def analyze(self, history_list):
        df = pd.DataFrame(history_list).tail(7).reset_index(drop=True)

        report = {
            "overall_status": 0,
            "ai_trend": [],
            "habit_shift": [],
            "weight_shift": []
        }

        if len(df) < 3:
            pred = self.predictor.predict(df.iloc[-1].to_dict())
            if pred['prediction'] == 1:
                report["overall_status"] = 2
                report["ai_trend"].append({
                    "level": 2,
                    "type": "ai_instant",
                    "reasons": pred['reasons'][:3]  # Lấy top 3 lý do
                })
            return report

        today_idx = len(df) - 1
        today_data = df.iloc[today_idx]

        abnormal_count = 0
        latest_reasons = []

        for i in range(len(df)):
            pred = self.predictor.predict(df.iloc[i].to_dict())
            if pred['prediction'] == 1:
                abnormal_count += 1
                latest_reasons = pred['reasons'][:3]

        if abnormal_count >= 3:
            report["ai_trend"].append({
                "level": 2,
                "type": "ai_cumulative",
                "days": abnormal_count,
                "reasons": latest_reasons
            })

        for col in self.habit_cols:
            baseline_val = df[col].iloc[:today_idx].max()
            diff = baseline_val - today_data[col]

            if diff >= 2:
                persisted_days = 0
                for val in df[col].iloc[today_idx::-1]:
                    if baseline_val - val >= 2:
                        persisted_days += 1
                    else:
                        break

                if persisted_days >= 5:
                    report["habit_shift"].append(
                        {"level": 2, "feature": col, "diff": int(diff), "days": persisted_days})
                elif persisted_days >= 3:
                    report["habit_shift"].append(
                        {"level": 1, "feature": col, "diff": int(diff), "days": persisted_days})

        baseline_weight = df['Weight_kg'].iloc[:today_idx].mean()
        pct = ((today_data['Weight_kg'] - baseline_weight) / baseline_weight) * 100

        if pct <= -10.0 or pct >= 20.0:
            report["weight_shift"].append({"level": 2, "pct": round(pct, 2)})
        elif pct <= -5.0 or pct >= 10.0:
            report["weight_shift"].append({"level": 1, "pct": round(pct, 2)})

        all_warnings = report["ai_trend"] + report["habit_shift"] + report["weight_shift"]

        if any(w['level'] == 2 for w in all_warnings):
            report["overall_status"] = 2
        elif any(w['level'] == 1 for w in all_warnings):
            report["overall_status"] = 1

        return report

__main__.PetHealthPredictor = PetHealthPredictor
try:
    predictor_instance = joblib.load('pet_health_predictor_with_shap.pkl')
    analyzer_instance = PetHealthTimeAnalyzer(predictor_instance)
except Exception as e:
    print(f"Lỗi load model: {e}")
    analyzer_instance = None

def get_prediction(data):
    if analyzer_instance:
        return analyzer_instance.analyze(data)
    return {"error": "Analyzer chưa được khởi tạo"}

if __name__ == '__main__':
    history_old_user = [
        {'date': 'Day 1', 'Weight_kg': 10.0, 'Morning_Eating': 2, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1, 'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2},
        {'date': 'Day 2', 'Weight_kg': 10.0, 'Morning_Eating': 2, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1, 'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2},
        {'date': 'Day 3', 'Weight_kg': 10.0, 'Morning_Eating': 2, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1, 'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2},
        {'date': 'Day 4', 'Weight_kg': 10.0, 'Morning_Eating': 2, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1, 'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2},
        {'date': 'Day 5', 'Weight_kg': 8.5,  'Morning_Eating': 0, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1, 'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2},
        {'date': 'Day 6', 'Weight_kg': 8.5,  'Morning_Eating': 0, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1, 'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2},
        {'date': 'Day 7', 'Weight_kg': 8.5,  'Morning_Eating': 0, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1, 'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2}
    ]

    report = get_prediction(history_old_user)
    print(report)