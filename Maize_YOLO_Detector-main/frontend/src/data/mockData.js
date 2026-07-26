// Mock data from test results for demonstration
export const mockDetectionResult = {
  upload_id: 11,
  original_filename: "maize_leaf_sample.png",
  upload_timestamp: "2026-02-22T21:01:46.986288+05:30",
  image_width: 763,
  image_height: 762,
  processing_time_ms: 3431,
  detections_count: 1,
  detections: [
    {
      disease_name: "Blight",
      confidence: 0.8547771573066711,
      severity: "mild",
      affected_area_percentage: 8.929536819458008,
      bounding_box: {
        x_min: 257.7375183105469,
        y_min: 114.72017669677734,
        x_max: 345.4377746582031,
        y_max: 706.700927734375,
        confidence: 0.8547771573066711
      }
    }
  ],
  status: "success",
  message: "Detected 1 disease(s)"
};

export const diseaseInfo = {
  "Blight": {
    scientific_name: "Exserohilum turcicum",
    description: "Northern Corn Leaf Blight is a fungal disease affecting maize plants",
    symptoms: [
      "Long, elliptical gray-green lesions on leaves",
      "Lesions may grow up to 6 inches long",
      "Older lesions turn tan or brown",
      "Disease progresses from lower to upper leaves"
    ],
    treatments: [
      "Apply fungicides at early disease stages",
      "Use resistant hybrid varieties",
      "Practice crop rotation with non-host crops",
      "Remove and destroy infected plant debris",
      "Ensure proper field drainage"
    ]
  },
  "Common rust": {
    scientific_name: "Puccinia sorghi",
    description: "Common rust is a fungal disease causing rusty pustules on maize leaves",
    symptoms: [
      "Small, circular to elongate pustules",
      "Rusty orange to brown colored spores",
      "Pustules on both leaf surfaces",
      "Yellow halo surrounding lesions"
    ],
    treatments: [
      "Apply fungicide when first pustules appear",
      "Plant resistant hybrids",
      "Monitor fields regularly during growth season",
      "Remove volunteer corn plants",
      "Maintain adequate plant nutrition"
    ]
  },
  "Gray Leaf Spot": {
    scientific_name: "Cercospora zeae-maydis",
    description: "Gray leaf spot is a foliar fungal disease affecting maize production",
    symptoms: [
      "Small rectangular lesions with parallel edges",
      "Gray to tan colored spots",
      "Lesions confined by leaf veins",
      "Severe infection causes premature leaf death"
    ],
    treatments: [
      "Use resistant corn hybrids",
      "Apply foliar fungicides during early infection",
      "Practice minimum tillage to reduce inoculum",
      "Rotate with non-host crops",
      "Manage crop residue properly"
    ]
  },
  "Healthy": {
    scientific_name: "N/A",
    description: "No disease detected. Plant appears healthy.",
    symptoms: [
      "Uniform green coloration",
      "No visible lesions or spots",
      "Healthy leaf structure"
    ],
    treatments: [
      "Continue regular monitoring",
      "Maintain proper irrigation",
      "Ensure balanced fertilization",
      "Practice preventive field management"
    ]
  }
};

export const modelInfo = {
  loaded: true,
  model_path: "model/best.pt",
  classes: {
    "0": "Blight",
    "1": "Common rust",
    "2": "Gray Leaf Spot",
    "3": "Healthy"
  },
  num_classes: 4,
  confidence_threshold: 0.25,
  iou_threshold: 0.45
};
