
const API_BASE_URL = "https://estateai-xi.vercel.app";

export async function predictHousePrice(propertyData) {
    const response = await fetch(`${API_BASE_URL}/predict`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(propertyData),
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Prediction failed");
    }

    return data;
}
