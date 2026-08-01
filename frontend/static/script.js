const API_BASE_URL = '/api';

function showTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(tab => {
        if (tab.classList.contains('active')) {
            tab.style.opacity = '0';
            setTimeout(() => {
                tab.classList.remove('active');
            }, 200);
        }
    });
    
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });
    
    setTimeout(() => {
        const selectedTab = document.getElementById(tabName + '-tab');
        selectedTab.classList.add('active');
        selectedTab.style.opacity = '0';
        setTimeout(() => {
            selectedTab.style.opacity = '1';
        }, 10);
    }, 200);
    
    event.target.classList.add('active');
    
    document.querySelectorAll('.result').forEach(result => {
        result.classList.remove('show');
    });
}

function showResult(elementId, message, isSuccess = true) {
    const resultDiv = document.getElementById(elementId);
    resultDiv.innerHTML = message;
    resultDiv.className = `result show ${isSuccess ? 'success' : 'error'}`;
    resultDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function showLoading(elementId) {
    const resultDiv = document.getElementById(elementId);
    resultDiv.innerHTML = '<div class="loading"></div>';
    resultDiv.className = 'result show';
    resultDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

async function predictStroke(event) {
    event.preventDefault();
    showLoading('stroke-result');
    
    const formData = new FormData(event.target);
    const data = {};
    formData.forEach((value, key) => {
        if (['Age', 'avg_glucose_level', 'bmi'].includes(key)) {
            data[key] = parseFloat(value);
        } else if (['hypertension', 'heart_disease'].includes(key)) {
            data[key] = parseInt(value);
        } else {
            data[key] = value;
        }
    });
    
    try {
        const response = await fetch(`${API_BASE_URL}/predict/stroke/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            const prediction = result.stroke_prediction;
            const probability = (result.stroke_probability * 100).toFixed(2);
            const riskLevel = prediction === 1 ? 'OUI' : 'NON';
            const riskColor = prediction === 1 ? '#dc3545' : '#28a745';
            
            const progressWidth = Math.min(probability, 100);
            const progressColor = prediction === 1 ? '#dc3545' : '#28a745';
            
            const message = `
                <div class="result-card">
                    <h3 style="margin-bottom: 20px; color: #333;">📊 Résultat de la Prédiction</h3>
                    <div style="text-align: center; margin: 25px 0;">
                        <span class="prediction-value" style="color: ${riskColor}; font-size: 2.5em; font-weight: bold; display: block; margin-bottom: 10px;">${riskLevel}</span>
                        <span class="risk-badge ${prediction === 1 ? 'high' : 'low'}" style="font-size: 1.1em; padding: 10px 20px;">
                            ${prediction === 1 ? '⚠️ Risque Élevé' : '✅ Risque Faible'}
                        </span>
                    </div>
                    <div style="margin: 25px 0;">
                        <p style="margin-bottom: 10px; font-weight: 600; color: #555;"><strong>Probabilité:</strong> ${probability}%</p>
                        <div class="progress-bar">
                            <div class="progress-fill" style="width: ${progressWidth}%; background: ${progressColor};"></div>
                        </div>
                    </div>
                    <div style="background: ${prediction === 1 ? '#fff3cd' : '#d4edda'}; padding: 15px; border-radius: 10px; margin-top: 20px; border-left: 4px solid ${prediction === 1 ? '#ffc107' : '#28a745'};">
                        <p style="margin: 0; line-height: 1.6;"><strong>💡 Recommandation:</strong><br>
                        ${prediction === 1 
                            ? '⚠️ <strong>Risque d\'AVC détecté.</strong> Consultez un médecin rapidement. Prenez soin de votre santé cardiovasculaire.' 
                            : '✅ <strong>Pas de risque d\'AVC détecté.</strong> Continuez à maintenir un mode de vie sain.'}</p>
                    </div>
                </div>
            `;
            showResult('stroke-result', message, true);
        } else {
            showResult('stroke-result', `<h3>Erreur</h3><p>${result.error || 'Une erreur est survenue'}</p>`, false);
        }
    } catch (error) {
        showResult('stroke-result', `<h3>Erreur</h3><p>Erreur de connexion: ${error.message}</p>`, false);
    }
}

async function predictGlucose(event) {
    event.preventDefault();
    showLoading('glucose-result');
    
    const formData = new FormData(event.target);
    const data = {};
    formData.forEach((value, key) => {
        if (key === 'Age' || key === 'BMI' || key === 'HbA1c') {
            data[key] = parseFloat(value);
        } else {
            data[key] = value;
        }
    });
    
    try {
        const response = await fetch(`${API_BASE_URL}/predict/glucose/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            const glucose = parseFloat(result.avg_glucose_prediction).toFixed(2);
            let status = '';
            let color = '#667eea';
            
            if (glucose < 100) {
                status = 'Normal';
                color = '#28a745';
            } else if (glucose < 125) {
                status = 'Pré-diabétique';
                color = '#ffc107';
            } else {
                status = 'Diabétique';
                color = '#dc3545';
            }
            
            let message = `
                <div class="result-card">
                    <h3 style="margin-bottom: 20px; color: #333;">🩺 Résultat de la Prédiction</h3>
                    <div style="text-align: center; margin: 25px 0;">
                        <span class="prediction-value" style="color: ${color}; font-size: 2.5em; font-weight: bold; display: block; margin-bottom: 10px;">${glucose} mg/dL</span>
                        <span class="risk-badge ${glucose < 100 ? 'low' : glucose < 125 ? 'moderate' : 'high'}" style="font-size: 1.1em; padding: 10px 20px;">
                            ${status}
                        </span>
                    </div>
                    <div class="stats-grid">
                        <div class="stat-item">
                            <span class="stat-value">${glucose}</span>
                            <span class="stat-label">mg/dL</span>
                        </div>
                        <div class="stat-item">
                            <span class="stat-value" style="color: ${color}">${status}</span>
                            <span class="stat-label">Statut</span>
                        </div>
                    </div>
            `;
            
            if (result.warnings && result.warnings.length > 0) {
                message += `<div style="background-color: #fff3cd; border: 1px solid #ffc107; border-radius: 5px; padding: 10px; margin: 10px 0;"><strong>⚠️ Avertissements:</strong><ul>`;
                result.warnings.forEach(warning => {
                    message += `<li>${warning}</li>`;
                });
                message += `</ul></div>`;
            }
            
            if (result.note) {
                message += `<div style="background-color: #d1ecf1; border: 1px solid #bee5eb; border-radius: 5px; padding: 10px; margin: 10px 0;"><strong>ℹ️ Note:</strong> ${result.note}</div>`;
            }
            
            message += `
                    <div style="background: ${glucose < 100 ? '#d4edda' : glucose < 125 ? '#fff3cd' : '#f8d7da'}; padding: 15px; border-radius: 10px; margin-top: 20px; border-left: 4px solid ${glucose < 100 ? '#28a745' : glucose < 125 ? '#ffc107' : '#dc3545'};">
                        <p style="margin: 0; line-height: 1.6;"><strong>💡 Recommandation:</strong><br>
                        ${glucose < 100 
                            ? '✅ Votre niveau de glucose est dans la normale.' 
                            : glucose < 125 
                            ? '⚠️ Surveillez votre alimentation et votre activité physique.' 
                            : '🔴 Consultez un médecin pour un suivi approprié.'}</p>
                    </div>
                </div>
            `;
            
            showResult('glucose-result', message, true);
        } else {
            showResult('glucose-result', `<h3>Erreur</h3><p>${result.error || 'Une erreur est survenue'}</p>`, false);
        }
    } catch (error) {
        showResult('glucose-result', `<h3>Erreur</h3><p>Erreur de connexion: ${error.message}</p>`, false);
    }
}

async function getRecommendations(event) {
    event.preventDefault();
    showLoading('recommendations-result');
    
    const formData = new FormData(event.target);
    const data = {};
    formData.forEach((value, key) => {
        if (key === 'Age' || key === 'BMI' || key === 'Glucose_Level') {
            data[key] = parseFloat(value);
        } else {
            data[key] = value;
        }
    });
    
    try {
        const response = await fetch(`${API_BASE_URL}/predict/recommend/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            const message = `
                <div class="result-card">
                    <h3 style="margin-bottom: 25px; color: #333; text-align: center;">✨ Recommandations Personnalisées</h3>
                    <div class="recommendation-box" style="background: linear-gradient(135deg, #fff5e6 0%, #ffe6cc 100%); border-left-color: #ff9800;">
                        <h4>🍽️ Recommandation Alimentaire</h4>
                        <p style="font-size: 1.1em; line-height: 1.8;">${result.diet_recommendation}</p>
                    </div>
                    <div class="recommendation-box" style="background: linear-gradient(135deg, #e6f3ff 0%, #cce6ff 100%); border-left-color: #2196F3;">
                        <h4>🏃 Recommandation d'Exercice</h4>
                        <p style="font-size: 1.1em; line-height: 1.8;">${result.exercise_recommendation}</p>
                    </div>
                    <div style="background: #f8f9fa; padding: 15px; border-radius: 10px; margin-top: 20px; border-left: 4px solid #667eea;">
                        <p style="margin: 0; font-style: italic; color: #666; line-height: 1.6;">
                            <strong>ℹ️ Note importante:</strong> Ces recommandations sont basées sur votre profil de santé. Consultez toujours un professionnel de santé pour des conseils personnalisés.
                        </p>
                    </div>
                </div>
            `;
            showResult('recommendations-result', message, true);
        } else {
            showResult('recommendations-result', `<h3>Erreur</h3><p>${result.error || 'Une erreur est survenue'}</p>`, false);
        }
    } catch (error) {
        showResult('recommendations-result', `<h3>Erreur</h3><p>Erreur de connexion: ${error.message}</p>`, false);
    }
}
