# Data mining enhancement for the Grazioso Salvare Dashboard.
# Uses MongoDB aggregation and machine learning to identify
# patterns within animal shelter records.

import pandas as pd
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


# Retrieve relevant dog records for clustering analysis.
def retrieve_dog_data(db):

    # Define the MongoDB aggregation pipeline.
    pipeline = [
        {
            "$match": {
                "animal_type": "Dog"
            }
        },
        {
            "$project": {
                "_id": 0,
                "animal_id": 1,
                "breed": 1,
                "age_upon_outcome_in_weeks": 1,
                "outcome_type": 1
            }
        }
    ]

    # Execute the aggregation pipeline through the CRUD module.
    records = db.aggregate(pipeline)

    # Convert the retrieved records into a Pandas DataFrame.
    return pd.DataFrame.from_records(records)

# Summarize dog records before clustering analysis.
def summarize_dog_data(db):

    # Define the MongoDB aggregation pipeline.
    pipeline = [
        {
            "$match": {
                "animal_type": "Dog"
            }
        },
        {
            "$facet": {
                "breed_distribution": [
                    {
                        "$group": {
                            "_id": "$breed",
                            "count": {"$sum": 1}
                        }
                    },
                    {
                        "$sort": {"count": -1}
                    }
                ],
                "outcome_distribution": [
                    {
                        "$group": {
                            "_id": "$outcome_type",
                            "count": {"$sum": 1}
                        }
                    },
                    {
                        "$sort": {"count": -1}
                    }
                ],
                "age_summary": [
                    {
                        "$group": {
                            "_id": None,
                            "total_records": {"$sum": 1},
                            "minimum_age": {
                                "$min": "$age_upon_outcome_in_weeks"
                            },
                            "maximum_age": {
                                "$max": "$age_upon_outcome_in_weeks"
                            },
                            "average_age": {
                                "$avg": "$age_upon_outcome_in_weeks"
                            }
                        }
                    }
                ]
            }
        }
    ]

    # Execute the aggregation pipeline through the CRUD module.
    results = db.aggregate(pipeline)

    # Return the summarized results.
    return results[0] if results else {}

# Clean and prepare dog records for clustering analysis.
def clean_dog_data(df):

    # Create a copy to preserve the original retrieved data.
    cleaned_df = df.copy()

    # Normalize categorical fields by removing extra whitespace.
    cleaned_df["breed"] = (
        cleaned_df["breed"].astype("string").str.strip()
    )

    cleaned_df["outcome_type"] = (
        cleaned_df["outcome_type"].astype("string").str.strip()
    )

    # Convert empty categorical values into missing values.
    cleaned_df["breed"] = cleaned_df["breed"].replace("", pd.NA)
    cleaned_df["outcome_type"] = (
        cleaned_df["outcome_type"].replace("", pd.NA)
    )

    # Convert age values into a consistent numeric format.
    cleaned_df["age_upon_outcome_in_weeks"] = pd.to_numeric(
        cleaned_df["age_upon_outcome_in_weeks"],
        errors="coerce"
    )

    # Remove records with missing required feature values.
    cleaned_df = cleaned_df.dropna(
        subset=[
            "breed",
            "outcome_type",
            "age_upon_outcome_in_weeks"
        ]
    )

    # Remove invalid negative or infinite age values.
    cleaned_df = cleaned_df[
        (cleaned_df["age_upon_outcome_in_weeks"] >= 0)
        & (cleaned_df["age_upon_outcome_in_weeks"] < float("inf"))
    ]

    # Reset the DataFrame index after cleaning.
    return cleaned_df.reset_index(drop=True)

# Prepare numerical and categorical features for clustering.
def prepare_clustering_features(cleaned_df):

    # Create a copy to preserve the cleaned records.
    feature_df = cleaned_df.copy()

    # Identify breed categories with at least 20 records.
    breed_counts = feature_df["breed"].value_counts()
    common_breeds = breed_counts[breed_counts >= 20].index

    # Group less common breeds into a separate category.
    feature_df["breed_group"] = feature_df["breed"].where(
        feature_df["breed"].isin(common_breeds),
        "Other Breeds"
    )

    # Define numerical and categorical features.
    numerical_features = ["age_upon_outcome_in_weeks"]
    categorical_features = ["breed_group", "outcome_type"]

    # Configure preprocessing for each feature type.
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "numerical",
                StandardScaler(),
                numerical_features
            ),
            (
                "categorical",
                OneHotEncoder(
                    handle_unknown="ignore",
                    sparse_output=False
                ),
                categorical_features
            )
        ]
    )

    # Transform the selected features into numerical values.
    transformed_features = preprocessor.fit_transform(feature_df)

    # Return the prepared records, transformed features,
    # and fitted preprocessor.
    return feature_df, transformed_features, preprocessor

# Evaluate different cluster counts to identify meaningful groupings.
def evaluate_cluster_counts(transformed_features):

    # Store the evaluation results for each cluster count.
    evaluation_results = []

    # Evaluate cluster counts ranging from 2 through 10.
    for k in range(2, 11):

        # Configure the K-means clustering algorithm.
        model = KMeans(
            n_clusters=k,
            random_state=42,
            n_init=10
        )

        # Fit the model and assign records to clusters.
        cluster_labels = model.fit_predict(transformed_features)

        # Calculate the silhouette score.
        score = silhouette_score(
            transformed_features,
            cluster_labels
        )

        # Store the evaluation metrics.
        evaluation_results.append({
            "cluster_count": k,
            "inertia": model.inertia_,
            "silhouette_score": score
        })

    # Convert the evaluation results into a DataFrame.
    return pd.DataFrame(evaluation_results)

# Apply K-means clustering to the prepared dog records.
def cluster_dog_data(feature_df, transformed_features, cluster_count):

    # Create a copy to preserve the prepared records.
    clustered_df = feature_df.copy()

    # Configure the K-means clustering algorithm.
    model = KMeans(
        n_clusters=cluster_count,
        random_state=42,
        n_init=10
    )

    # Assign each record to a cluster.
    cluster_labels = model.fit_predict(transformed_features)

    # Add cluster assignments to the DataFrame.
    clustered_df["cluster"] = cluster_labels + 1

    # Return the clustered records and fitted model.
    return clustered_df, model

# Summarize the characteristics of each identified cluster.
def summarize_clusters(clustered_df):

    # Store the summary information for each cluster.
    cluster_summaries = []

    # Calculate the total number of clustered records.
    total_records = len(clustered_df)

    # Analyze each cluster individually.
    for cluster_id, cluster_records in clustered_df.groupby("cluster"):

        # Calculate the number of records in the cluster.
        record_count = len(cluster_records)

        # Identify the five most common original breeds.
        top_breeds = (
            cluster_records["breed"].value_counts().head(5)
        )

        # Calculate the distribution of shelter outcomes.
        outcome_counts = (
            cluster_records["outcome_type"].value_counts()
        )

        # Calculate age statistics for the cluster.
        ages = cluster_records["age_upon_outcome_in_weeks"]

        # Store the summarized cluster characteristics.
        cluster_summaries.append({
            "cluster": int(cluster_id),
            "record_count": record_count,
            "percentage": round(
                (record_count / total_records) * 100, 2
            ),
            "minimum_age_weeks": round(ages.min(), 2),
            "maximum_age_weeks": round(ages.max(), 2),
            "average_age_weeks": round(ages.mean(), 2),
            "top_breeds": top_breeds.to_dict(),
            "outcome_distribution": outcome_counts.to_dict(),
            "most_common_outcome": outcome_counts.idxmax()
        })

    # Return the cluster summaries as a DataFrame.
    return pd.DataFrame(cluster_summaries)