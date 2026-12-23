
# Bank Signature Verification System

## Overview

The Bank Signature Verification System is a Python-based
demo application designed to compare handwritten signatures
submitted on cheque images against registered customer
specimen signatures.

The application uses image processing and structural
similarity techniques to calculate an image similarity score.

## Features

- Customer registration using unique customer IDs.
- Upload and storage of 1–3 specimen signatures per customer.
- SQLite database for customer and signature records.
- Upload of submitted cheque signature images.
- Comparison against all registered specimen signatures.
- Individual similarity scores and best matching score.
- Manual review status for verification results.
- Simple Flask-based web interface.

## Technology Stack

- Python 3.11
- Flask
- OpenCV
- NumPy
- scikit-image
- SQLite
- HTML
- CSS

## Project Structure

```text
signature_verification/
├── app.py
├── signature_verifier.py
├── preprocessing.py
├── requirements.txt
├── README.md
├── storage/
│   └── signatures/
├── templates/
│   ├── index.html
│   ├── register.html
│   └── verify.html
└── static/
    └── style.css
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd signature_verification
```

### 2. Create a virtual environment

Windows:

```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
```

Mac/Linux:

```bash
python3.11 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

### 5. Open in browser

http://127.0.0.1:5000

## Application Workflow

1. Register a customer using a unique customer ID.
2. Upload up to three original specimen signatures.
3. Open the Signature Verification page.
4. Select the registered customer.
5. Upload a signature extracted from a submitted cheque.
6. The application compares it with all stored specimens.
7. The highest similarity score is displayed.

## Comparison Methodology

The demo uses:

- Image preprocessing with OpenCV.
- Otsu thresholding.
- Structural Similarity Index (SSIM).
- Hu image moments for shape comparison.
- Weighted combination of similarity scores.

The highest score among the registered reference signatures
is displayed.

## Limitations

- This is an experimental image similarity prototype.
- It does not use a trained machine learning model.
- It does not establish the identity of the signer.
- A high similarity score does not guarantee authenticity.
- Image quality, scanning conditions and signature variation
  can affect the result.
- Forgery detection has not been validated.
- The demo requires cropped signature images rather than
  automatically locating signatures on full cheque images.

## Future Enhancements

- Siamese neural network for signature verification.
- Better signature segmentation from cheque images.
- Multiple reference signature management.
- Verification history and audit logs.
- Role-based access control.
- Secure image storage and encryption.
- Validation using representative genuine and forged samples.

## Disclaimer

This application is developed for educational and
demonstration purposes only. It must not be used as the
sole basis for approving or rejecting banking transactions.
