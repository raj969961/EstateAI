
import { useState } from "react";
import { motion } from "framer-motion";
import {
  Home,
  Building2,
  MapPin,
  ArrowRight,
  Sparkles,
  LoaderCircle,
  CheckCircle2,
} from "lucide-react";
import { predictHousePrice } from "./api";
import ChatWidget from "./ChatWidget";

const initialForm = {
  area_sqft: 1450,
  Bathroom: 3,
  Balcony: 2,
  floor_num: 5,
  total_floors: 20,
  bhk: 3,
  location: "noida",
  Furnishing: "Semi-Furnished",
  Status: "Ready to Move",
  Transaction: "Resale",
  facing: "Unknown",
  Ownership: "Leasehold",
  locality: "greater noida west",
  Society_final: "Unknown",
};

const fields = [
  { label: "Area (sq. ft.)", name: "area_sqft" },
  { label: "Bedrooms (BHK)", name: "bhk" },
  { label: "Bathrooms", name: "Bathroom" },
  { label: "Balconies", name: "Balcony" },
  { label: "Floor number", name: "floor_num" },
  { label: "Total floors", name: "total_floors" },
];

const choices = [
  {
    label: "City",
    name: "location",
    options: ["noida", "greater noida"],
  },
  {
    label: "Locality",
    name: "locality",
    options: [
      "greater noida west",
      "noida",
      "yamuna expressway",
    ],
  },
  {
    label: "Furnishing",
    name: "Furnishing",
    options: ["Furnished", "Semi-Furnished", "Unfurnished"],
  },
  {
    label: "Property Status",
    name: "Status",
    options: ["Ready to Move", "Under Construction"],
  },
  {
    label: "Transaction",
    name: "Transaction",
    options: ["Resale", "New Property"],
  },
  {
    label: "Facing",
    name: "facing",
    options: [
      "Unknown",
      "East",
      "West",
      "North",
      "South",
      "North-East",
      "North-West",
      "South-East",
      "South-West",
    ],
  },
  {
    label: "Ownership",
    name: "Ownership",
    options: ["Leasehold", "Freehold", "Power of Attorney"],
  },
];

function App() {
  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const handleChange = (e) => {
    const { name, value } = e.target;

    setForm((previous) => ({
      ...previous,
      [name]: [
        "area_sqft",
        "Bathroom",
        "Balcony",
        "floor_num",
        "total_floors",
        "bhk",
      ].includes(name)
          ? Number(value)
          : value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const prediction = await predictHousePrice(form);
      setResult(prediction);
    } catch (err) {
      setError(err.message || "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const formatPrice = (value) => {
    if (value === undefined || value === null) {
      return "Not available";
    }

    return new Intl.NumberFormat("en-IN", {
      maximumFractionDigits: 2,
    }).format(value);
  };

  return (
      <>
        <style>{`
        * { box-sizing: border-box; }

        body {
          margin: 0;
          background: #f7f7f3;
          color: #18251f;
          font-family: Inter, Arial, sans-serif;
        }

        .app { min-height: 100vh; }

        .navbar {
          height: 76px;
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 0 8%;
          background: white;
          border-bottom: 1px solid #e8ebe6;
        }

        .brand {
          display: flex;
          align-items: center;
          gap: 10px;
          font-size: 23px;
          font-weight: 800;
          letter-spacing: -1px;
        }

        .brand-icon {
          background: #173e32;
          color: white;
          width: 38px;
          height: 38px;
          display: grid;
          place-items: center;
          border-radius: 11px;
        }

        .nav-tag {
          color: #537064;
          font-size: 13px;
          font-weight: 600;
        }

        .hero {
          padding: 76px 8% 65px;
          color: white;
          background:
            linear-gradient(100deg, rgba(12,35,29,.96), rgba(15,52,42,.83)),
            url('https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?w=1800')
            center/cover;
        }

        .hero-content { max-width: 760px; }

        .eyebrow {
          display: inline-flex;
          align-items: center;
          gap: 8px;
          color: #b7d9c6;
          font-size: 12px;
          font-weight: 700;
          letter-spacing: 2px;
          text-transform: uppercase;
        }

        .hero h1 {
          font-size: clamp(38px, 6vw, 65px);
          line-height: 1.06;
          letter-spacing: -2.5px;
          margin: 20px 0;
        }

        .hero h1 span { color: #a7d6b9; }

        .hero p {
          max-width: 590px;
          color: #d2dfd7;
          font-size: 16px;
          line-height: 1.8;
        }

        .main {
          max-width: 1150px;
          margin: -28px auto 70px;
          padding: 0 22px;
          position: relative;
        }

        .panel {
          background: white;
          border: 1px solid #e7eae5;
          border-radius: 20px;
          padding: 35px;
          box-shadow: 0 18px 55px rgba(21,46,35,.09);
        }

        .panel-heading {
          display: flex;
          align-items: center;
          gap: 13px;
          margin-bottom: 28px;
        }

        .panel-icon {
          width: 46px;
          height: 46px;
          border-radius: 13px;
          background: #eaf3ed;
          color: #1e6347;
          display: grid;
          place-items: center;
        }

        .panel-heading h2 {
          margin: 0 0 5px;
          font-size: 22px;
        }

        .panel-heading p {
          margin: 0;
          color: #78857d;
          font-size: 13px;
        }

        .section-label {
          font-size: 12px;
          font-weight: 800;
          color: #648071;
          letter-spacing: 1.5px;
          text-transform: uppercase;
          margin: 30px 0 17px;
        }

        .form-grid {
          display: grid;
          grid-template-columns: repeat(3, minmax(0, 1fr));
          gap: 19px;
        }

        .field label {
          display: block;
          margin-bottom: 9px;
          font-size: 13px;
          font-weight: 650;
          color: #34483c;
        }

        .field input, .field select {
          width: 100%;
          height: 48px;
          border: 1px solid #dce4dd;
          border-radius: 9px;
          background: #fbfcfa;
          padding: 0 13px;
          font-size: 14px;
          color: #20372b;
          outline: none;
        }

        .field input:focus, .field select:focus {
          border-color: #3c8764;
          box-shadow: 0 0 0 3px rgba(60,135,100,.1);
        }

        .predict-btn {
          margin-top: 30px;
          width: 100%;
          height: 55px;
          border: 0;
          border-radius: 10px;
          background: #1b4938;
          color: white;
          font-size: 15px;
          font-weight: 750;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 10px;
          transition: .2s;
        }

        .predict-btn:hover {
          background: #27664d;
          transform: translateY(-1px);
        }

        .predict-btn:disabled {
          opacity: .65;
          cursor: wait;
        }

        .result {
          margin-top: 25px;
          padding: 25px;
          border-radius: 14px;
          background: #edf6ef;
          border: 1px solid #d5e9d9;
        }

        .result-label {
          color: #537361;
          font-size: 13px;
          font-weight: 700;
        }

        .result-price {
          font-size: clamp(30px, 5vw, 44px);
          color: #174b34;
          font-weight: 850;
          margin: 10px 0;
        }

        .result-note {
          font-size: 13px;
          color: #64776b;
          line-height: 1.6;
        }

        .error {
          margin-top: 20px;
          padding: 15px;
          background: #fff0ee;
          color: #a52c20;
          border-radius: 9px;
          font-size: 14px;
        }

        .footer {
          text-align: center;
          color: #87928a;
          font-size: 12px;
          padding: 0 20px 35px;
        }

        @media(max-width: 760px) {
          .navbar { padding: 0 5%; }
          .hero { padding: 60px 6% 65px; }
          .main { padding: 0 13px; }
          .panel { padding: 23px 18px; }
          .form-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 16px 12px;
          }
        }

        @media(max-width: 450px) {
          .form-grid { grid-template-columns: 1fr; }
          .nav-tag { display: none; }
        }
      `}</style>

        <div className="app">
          <nav className="navbar">
            <div className="brand">
              <div className="brand-icon">
                <Building2 size={22} />
              </div>
              EstateAI
            </div>
            <div className="nav-tag">
              AI-POWERED REAL ESTATE INSIGHTS
            </div>
          </nav>

          <header className="hero">
            <motion.div
                className="hero-content"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.7 }}
            >
              <div className="eyebrow">
                <Sparkles size={15} />
                Smarter property decisions
              </div>

              <h1>
                Find the true value of your <span>next home.</span>
              </h1>

              <p>
                Get an AI-powered estimated property price for Noida and
                Greater Noida. Enter your property details and let our
                machine learning model do the analysis.
              </p>
            </motion.div>
          </header>

          <main className="main">
            <motion.section
                className="panel"
                initial={{ opacity: 0, y: 25 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.15, duration: 0.6 }}
            >
              <div className="panel-heading">
                <div className="panel-icon">
                  <Home size={23} />
                </div>
                <div>
                  <h2>Property Price Estimator</h2>
                  <p>
                    Enter your property details to generate an estimate.
                  </p>
                </div>
              </div>

              <form onSubmit={handleSubmit}>
                <div className="section-label">
                  Property specifications
                </div>

                <div className="form-grid">
                  {fields.map((field) => (
                      <div className="field" key={field.name}>
                        <label htmlFor={field.name}>
                          {field.label}
                        </label>
                        <input
                            id={field.name}
                            name={field.name}
                            type="number"
                            min="0"
                            required
                            value={form[field.name]}
                            onChange={handleChange}
                        />
                      </div>
                  ))}
                </div>

                <div className="section-label">
                  Location and property details
                </div>

                <div className="form-grid">
                  {choices.map((field) => (
                      <div className="field" key={field.name}>
                        <label htmlFor={field.name}>
                          {field.label}
                        </label>
                        <select
                            id={field.name}
                            name={field.name}
                            value={form[field.name]}
                            onChange={handleChange}
                        >
                          {field.options.map((option) => (
                              <option value={option} key={option}>
                                {option}
                              </option>
                          ))}
                        </select>
                      </div>
                  ))}

                  <div className="field">
                    <label htmlFor="Society_final">
                      Society name (optional)
                    </label>
                    <input
                        id="Society_final"
                        name="Society_final"
                        type="text"
                        value={form.Society_final}
                        onChange={handleChange}
                        placeholder="Enter society name"
                    />
                  </div>
                </div>

                <button
                    className="predict-btn"
                    type="submit"
                    disabled={loading}
                >
                  {loading ? (
                      <>
                        <LoaderCircle size={19} />
                        Calculating estimate...
                      </>
                  ) : (
                      <>
                        Estimate Property Price
                        <ArrowRight size={19} />
                      </>
                  )}
                </button>
              </form>

              {error && <div className="error">Error: {error}</div>}

              {result && (
                  <motion.div
                      className="result"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                  >
                    <div className="result-label">
                      <CheckCircle2
                          size={15}
                          style={{ verticalAlign: "middle" }}
                      />{" "}
                      YOUR ESTIMATED PROPERTY PRICE
                    </div>

                    <div className="result-price">
                      ₹{formatPrice(result.predicted_price_lakh)} Lakh
                    </div>

                    <div className="result-note">
                      {result.note ||
                          "This is an AI-generated estimate based on the property details provided. Actual market prices may vary."}
                    </div>
                  </motion.div>
              )}
            </motion.section>
          </main>

          <footer className="footer">
            <MapPin
                size={13}
                style={{ verticalAlign: "middle" }}
            />{" "}
            Built for Noida & Greater Noida property estimates · EstateAI
          </footer>
        </div>

        <ChatWidget />
      </>
  );
}

export default App;
