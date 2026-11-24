# Mathematical & Scientific Methodology Documentation

**Project Title:** Weather-Aware Air-Pollution Exposure Equity Analysis System for Decision Support  
**Problem ID:** SIH26082 | **Course:** AI Foundations (CO3, CO4, CO5)

---

## 1. Mathematical Formulations

### 1.1 National Air Quality Index (NAQI) Piecewise Linear Formulation
Under the Indian Central Pollution Control Board (CPCB) standard, the sub-index $I_p$ for pollutant concentration $C_p$ is calculated using piecewise linear interpolation:

$$I_p = I_{low} + \frac{I_{high} - I_{low}}{B_{high} - B_{low}} \times (C_p - B_{low})$$

Where:
- $B_{low}, B_{high}$ represent the concentration breakpoints corresponding to the specific air quality category.
- $I_{low}, I_{high}$ represent the AQI index breakpoints (e.g., 0–50 for Good, 51–100 for Satisfactory, etc.).
- The overall composite continuous AQI is defined by the maximum dominant sub-index:
  $$\text{AQI} = \max\left(I_{PM2.5}, I_{PM10}, I_{NO2}, I_{SO2}, I_{CO}, I_{O3}\right)$$

---

### 1.2 Atmospheric Physics & Dispersion Modeling

#### A. Ventilation / Dispersion Index ($V_i$)
The capacity of the planetary boundary layer to dilute and transport ground-level pollutants is modeled by:

$$V_i = W_s \times \left(1.0 + \frac{T}{50.0}\right)$$

Where $W_s$ is horizontal wind speed in meters per second ($m/s$) and $T$ is dry-bulb temperature in Celsius (°C). Higher temperatures elevate the planetary boundary layer through buoyant thermal updrafts, amplifying mixing volume.

#### B. Humid Stagnation Indicator ($S_{inversion}$)
During winter months in urban basins, high relative humidity ($RH$) and near-zero wind velocity trap pollutants close to the surface:

$$S_{inversion} = \left(\frac{RH}{100.0}\right) \times \max\left(0.0, 35.0 - W_s\right)$$

#### C. Wet Scavenging Precipitation Factor ($S_{rain}$)
Precipitation actively removes particulate aerosols from the troposphere via impaction and Brownian collision (wet deposition):

$$S_{rain} = \exp\left(-\frac{R}{8.0}\right)$$

Where $R$ is accumulated precipitation in millimeters ($mm$). When $R = 0$, $S_{rain} = 1.0$ (no scavenging); as rainfall intensifies ($R > 20$ mm), $S_{rain} \to 0$, drastically suppressing particulate loading.

#### D. Particulate Size Fraction Ratio
$$R_{pm} = \frac{C_{PM2.5}}{C_{PM10} + 10^{-5}}$$
Characterizes the proportion of fine respirable aerosols ($PM_{2.5}$) derived from high-temperature combustion versus coarse crustal dust ($PM_{10}$).

---

## 2. Supervised Regression Formulation

Given feature vector $\mathbf{x}_i \in \mathbb{R}^d$ and scalar target $y_i \in \mathbb{R}$ representing ground-truth continuous AQI:

### 2.1 Gradient Boosting Regressor (GBR)
The ensemble prediction $\hat{y}_i = F_M(\mathbf{x}_i)$ is formed iteratively across $M$ additive decision trees:

$$F_0(\mathbf{x}) = \arg\min_{\gamma} \sum_{i=1}^N L(y_i, \gamma)$$

For stage $m = 1, \dots, M$:
1. Compute pseudo-residuals:
   $$\tilde{r}_{im} = -\left[ \frac{\partial L(y_i, F(\mathbf{x}_i))}{\partial F(\mathbf{x}_i)} \right]_{F(\mathbf{x}) = F_{m-1}(\mathbf{x})}$$
2. Fit a regression tree $h_m(\mathbf{x})$ to targets $\tilde{r}_{im}$.
3. Update model with shrinkage learning rate $\nu = 0.08$:
   $$F_m(\mathbf{x}) = F_{m-1}(\mathbf{x}) + \nu \sum_{j=1}^{J_m} \gamma_{jm} \mathbf{1}(\mathbf{x} \in R_{jm})$$

---

## 3. Algorithmic Fairness & Equity Auditing Formulation

Let $A \in \{\text{High}, \text{Medium}, \text{Low}\}$ represent the monitoring station density attribute of locality $l$.
For each stratum $a \in A$, we compute:

$$\text{MAE}_a = \frac{1}{|D_a|} \sum_{i \in D_a} |y_i - \hat{y}_i|$$
$$\text{RMSE}_a = \sqrt{\frac{1}{|D_a|} \sum_{i \in D_a} (y_i - \hat{y}_i)^2}$$
$$\text{Bias}_a = \frac{1}{|D_a|} \sum_{i \in D_a} (y_i - \hat{y}_i)$$

### Empirical Fairness Gap:
$$\Delta_{\text{fairness}} = \text{MAE}_{\text{Low}} - \text{MAE}_{\text{High}}$$

A statistically significant positive value ($\Delta_{\text{fairness}} > 0$) proves that the predictive model is subject to disparate error rates induced by environmental sensor sparsity.

---

## 4. Calibrated Uncertainty Estimation

### 4.1 Residual-Based Prediction Intervals
Let $e_i = |y_i - \hat{y}_i|$ be the absolute validation residuals. For target coverage probability $1 - \alpha$ (e.g. 95%, $\alpha = 0.05$):

$$q_{1-\alpha} = \text{Quantile}_{1-\alpha}\left( \{ e_i \}_{i \in D_{val}} \right)$$

The calibrated prediction interval is formulated as:
$$\left[ \max(0, \hat{y} - q_{1-\alpha}), \quad \min(500, \hat{y} + q_{1-\alpha}) \right]$$

### 4.2 Four-Pillar Composite Data Confidence Indicator
$$S_{confidence} = C_{data} + C_{coverage} + C_{proximity} + C_{precision}$$

Where:
- $C_{data} \in [0, 30]$: Completeness of input measurements.
- $C_{coverage} \in \{12, 25, 35\}$: Telemetry station density tier point assignment.
- $C_{proximity} \in [0, 20]$: Normalized Mahalanobis / Z-score distance from training feature centroid.
- $C_{precision} \in [3, 15]$: Inverse penalty on interval half-width.
Total score ranges continuously from $0.0\%$ to $100.0\%$.
