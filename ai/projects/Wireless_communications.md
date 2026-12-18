# Wireless Communications

Source: https://dohaison.github.io/projects/Wireless_communications/
Category: Work
Summary: Advanced research, algorithms, and 5G/6G wireless communications

Wireless communication systems are undergoing a paradigm shift towards 5G-Advanced and 6G networks, driven by Extremely Large-Scale Antenna Arrays (ELAA), near-field propagation, high-frequency spectrums, and artificial intelligence. My research focuses on developing innovative channel estimation algorithms, informed system identification frameworks, and deep learning models for next-generation physical layers.

Our solutions span theoretical performance limits (Cramér-Rao Bounds), robust channel identification (InSI framework, semi-blind equalizers), and deep learning-based channel estimators (RACNN, ISDNN).

Our Research Approaches

**01** System Identification

#### Informed System Identification (InSI) Toolbox

Semi-blind Equalization · Induced Properties · Prior Knowledge

Conventional blind channel estimation suffers from high sample requirements and phase ambiguities. InSI is our developed MATLAB framework that incorporates high-level prior information, induced signal properties, and semi-blind processing to overcome these limitations.

InSI evaluates Cramér-Rao Bounds (CRB) across FIR, specular, and structured channel models, providing optimal estimation accuracy for complex MIMO-OFDM communication systems.

Son, [MSc Thesis (2023)](https://dohaison.github.io/assets/pdf/2023_Thesis.pdf); Son et al., [APSIPA ASC (2023)](https://doi.org/10.1109/APSIPAASC58517.2023.10317233); Repository: [InSI](https://github.com/DoHaiSon/InSI).

![Informed System Identification Framework](https://dohaison.github.io/assets/img/Wireless/InSI_Solution.png)

Informed System Identification framework & Cramér-Rao bound analysis.

**02** 6G Near-Field

#### Near-Field Communication & Ray-Tracing Channel Models

Extremely Large Antenna Arrays (ELAA) · RACNN Deep Learning

In 6G networks, Extremely Large-Scale Antenna Arrays (ELAA) expand the near-field region where spherical wavefronts dominate. We develop ray-tracing propagation models and deep learning architectures to tackle near-field channel estimation.

Our proposed Residual Attention Convolutional Neural Network (RACNN) captures spatial spherical correlations, achieving superior channel estimation accuracy with significantly reduced training complexity.

Khang, Son et al., ATC (2026); Khang, Son et al., [VNU JCSCE (2026)](https://doi.org/10.25073/2588-1086/vnucsce.7077); Lam, Son et al., [CITA (2025)](https://link.springer.com/chapter/10.1007/978-3-032-00972-2_29); Repository: [RACNN](https://github.com/DoHaiSon/RACNN).

![6G Near-Field Ray Tracing & RACNN](https://dohaison.github.io/assets/img/Wireless/NearField_6G.png)

Spherical wavefront ray-tracing & RACNN deep learning for 6G near-field.

**03** Massive MIMO

#### Deep Neural Networks & 3D Antenna Array Geometry

ISDNN Deep Learning · Array Geometry (ULA, UCyA) Analysis

Massive MIMO systems require accurate estimation of high-dimensional channel matrices under varying SNR levels. We design ISDNN, a customized deep neural network architecture for fast and robust Massive MIMO channel estimation.

Additionally, we perform comprehensive Cramér-Rao Bound (CRB) impact analyses on 3D antenna array geometries (Uniform Linear, Uniform Cylindrical Arrays), establishing physical array design guidelines.

Son, Lam et al., [HaUI JST (2024)](https://doi.org/10.57001/huih5804.2024.366); Son et al., [IEEE SSP (2023)](https://doi.org/10.1109/SSP53291.2023.10208041).

![Massive MIMO DNN & Antenna Geometry](https://dohaison.github.io/assets/img/Wireless/Massive_MIMO.png)

ISDNN neural network architecture & 3D antenna array geometry performance.

Publications

#### Journals

1. Nguyen The Khang, **Do Hai Son**, Tran Trong Duy, Le Thanh Trung, Tran Thi Thuy Quynh, Karim Abed-Meraim, Merouane Debbah, and Nguyen Linh Trung. *[Ray-Tracing Channel Models for Near-Field Communication](https://doi.org/10.25073/2588-1086/vnucsce.7077)*. **VNU Journal of Science: Computer Science and Communication Engineering**, 42(3):1-24, June 2026.
2. **Do Hai Son**, Vu Tung Lam, and Tran Thi Thuy Quynh. *[ISDNN: A Deep Neural Network for Channel Estimation in Massive MIMO systems](https://doi.org/10.57001/huih5804.2024.366)*. **Hanoi University of Industry Journal of Science and Technology**, 60(11):48-54, November 2024.

#### Conferences

1. Nguyen The Khang, **Do Hai Son**, Tran Trong Duy, Thanh Trung Le, Nguyen Viet Dung, Karim Abed-Meraim, and Nguyen Linh Trung. *Near-field Channel Estimation via Deep Unfolding for Extremely Large-scale Antenna Array*. **In International Conference on Advanced Technologies for Communications (ATC)**, Quy Nhon, Vietnam, pp. 562--567, October 2026. **[Best paper award]**
2. Vu Tung Lam, **Do Hai Son**, Tran Thi Thuy Quynh, and Le Trung Thanh. *[RACNN: Residual Attention Convolutional Neural Network for Near-Field Channel Estimation in 6G Wireless Communications](https://link.springer.com/chapter/10.1007/978-3-032-00972-2_29)*. **In Conference on Information Technology and its Applications (CITA)**, Phnom Penh, Cambodia, July 2025.
3. Hai Pham Anh, Tran Trong Duy, **Do Hai Son**, Karim Abed-Meraim, and Nguyen Linh Trung. *[FlowEKF: Flow-based Extended Kalman filter](https://ieeexplore.ieee.org/document/11249365)*. **In Asia Pacific Signal and Information Processing Association Annual Summit and Conference (APSIPA ASC)**, Singapore, October 2025.
4. **Do Hai Son**, Karim Abed-Meraim, Tran Trong Duy, Nguyen Linh Trung, and Tran Thi Thuy Quynh. *[On the Semi-Blind Mutually Referenced Equalizers for MIMO Systems](https://doi.org/10.1109/APSIPAASC58517.2023.10317233)*. **In Asia Pacific Signal and Information Processing Association Annual Summit and Conference (APSIPA ASC)**, Taipei, Taiwan, November 2023.
5. **Do Hai Son** and Tran Thi Thuy Quynh. *[Impact Analysis of Antenna Array Geometry on Performance of Semi-blind Structured Channel Estimation for massive MIMO-OFDM systems](https://doi.org/10.1109/SSP53291.2023.10208041)*. **In IEEE Statistical Signal Processing Workshop (SSP)**, Hanoi, Vietnam, July 2023.

#### Books & Theses

1. **Do Hai Son**. *[Nghiên cứu nhận dạng hệ thống với tri thức mới cho hệ thống truyền thông MIMO kích thước lớn](https://dohaison.github.io/assets/pdf/2023_Thesis.pdf)*. **Luận văn Thạc sĩ**, Trường Đại học Công nghệ, Đại học Quốc gia Hà Nội, Tháng 6/2023.
