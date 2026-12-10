
import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";

import {
    MessageCircle,
    X,
    Send,
    Sparkles,
    Bot,
    User,
    LoaderCircle,
    Trash2,
} from "lucide-react";


const CHAT_API = "https://estateai-xi.vercel.app/chat";

const STORAGE_KEY = "estateai_chat_history_v2";
const PROFILE_STORAGE_KEY = "estateai_buyer_profile_v1";

const MAX_HISTORY_MESSAGES = 40;


const INITIAL_MESSAGE = {
    role: "model",
    content:
        "Hello! 👋 Main EstateAI Assistant hoon. Aap Noida aur Greater Noida ki property prices, budget planning aur real estate se related questions pooch sakte hain.",
};


const CLEARED_MESSAGE = {
    role: "model",
    content:
        "Hello! 👋 Main EstateAI Assistant hoon. Aapki kya help kar sakta hoon?",
};


// --------------------------------------------------
// Load saved chat messages
// --------------------------------------------------

function loadSavedMessages() {

    try {

        const raw = window.localStorage.getItem(
            STORAGE_KEY
        );

        if (!raw) {
            return [INITIAL_MESSAGE];
        }

        const parsed = JSON.parse(raw);

        if (
            !Array.isArray(parsed) ||
            parsed.length === 0
        ) {
            return [INITIAL_MESSAGE];
        }

        const validMessages = parsed.filter(
            (item) =>
                item &&
                (
                    item.role === "user" ||
                    item.role === "model"
                ) &&
                typeof item.content === "string" &&
                item.content.trim().length > 0
        );

        return validMessages.length > 0
            ? validMessages.slice(-MAX_HISTORY_MESSAGES)
            : [INITIAL_MESSAGE];

    } catch {

        return [INITIAL_MESSAGE];

    }
}


// --------------------------------------------------
// Load saved buyer profile
// --------------------------------------------------

function loadBuyerProfile() {

    try {

        const raw = window.localStorage.getItem(
            PROFILE_STORAGE_KEY
        );

        if (!raw) {
            return {};
        }

        const parsed = JSON.parse(raw);

        return (
            parsed &&
            typeof parsed === "object" &&
            !Array.isArray(parsed)
        )
            ? parsed
            : {};

    } catch {

        return {};

    }
}


// --------------------------------------------------
// Main ChatWidget component
// --------------------------------------------------

function ChatWidget() {

    const [isOpen, setIsOpen] = useState(false);

    const [message, setMessage] = useState("");

    const [loading, setLoading] = useState(false);

    const [messages, setMessages] = useState(
        () => loadSavedMessages()
    );

    const [buyerProfile, setBuyerProfile] = useState(
        () => loadBuyerProfile()
    );

    const bottomRef = useRef(null);


    // --------------------------------------------------
    // Save chat messages automatically
    // --------------------------------------------------

    useEffect(() => {

        try {

            window.localStorage.setItem(
                STORAGE_KEY,
                JSON.stringify(
                    messages.slice(-MAX_HISTORY_MESSAGES)
                )
            );

        } catch {

            // Ignore storage errors.

        }

    }, [messages]);


    // --------------------------------------------------
    // Save buyer profile automatically
    // --------------------------------------------------

    useEffect(() => {

        try {

            window.localStorage.setItem(
                PROFILE_STORAGE_KEY,
                JSON.stringify(buyerProfile)
            );

        } catch {

            // Ignore storage errors.

        }

    }, [buyerProfile]);


    // --------------------------------------------------
    // Auto scroll to latest message
    // --------------------------------------------------

    useEffect(() => {

        bottomRef.current?.scrollIntoView({
            behavior: "smooth"
        });

    }, [messages, loading, isOpen]);


    // --------------------------------------------------
    // Send message to backend
    // --------------------------------------------------

    const sendMessage = async (e) => {

        e.preventDefault();

        const text = message.trim();

        if (!text || loading) {
            return;
        }

        const previousMessages = messages;

        const updatedMessages = [
            ...previousMessages,
            {
                role: "user",
                content: text
            }
        ];

        setMessages(updatedMessages);

        setMessage("");

        setLoading(true);


        try {

            // Prepare conversation history.

            const history = previousMessages
                .filter((item) => item.content)
                .slice(-MAX_HISTORY_MESSAGES)
                .map((item) => ({
                    role: item.role,
                    content: item.content
                }));


            // Send message, history and buyer profile.

            const response = await fetch(CHAT_API, {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({

                    message: text,

                    history,

                    buyer_profile: buyerProfile

                })

            });


            const data = await response.json();


            if (!response.ok) {

                throw new Error(
                    data.detail ||
                    "Unable to connect with EstateAI."
                );

            }


            // Update buyer profile received from backend.

            if (
                data.buyer_profile &&
                typeof data.buyer_profile === "object" &&
                !Array.isArray(data.buyer_profile)
            ) {

                setBuyerProfile(data.buyer_profile);

            }


            // Add assistant response.

            setMessages((previous) => [

                ...previous,

                {
                    role: "model",
                    content: (
                        data.reply ||
                        "No response received."
                    )
                }

            ]);


        } catch (error) {

            setMessages((previous) => [

                ...previous,

                {
                    role: "model",

                    content:
                        "Sorry! Abhi assistant se connect nahi ho pa raha. Please thodi der baad try karein. (" +
                        error.message +
                        ")"
                }

            ]);

        } finally {

            setLoading(false);

        }

    };


    // --------------------------------------------------
    // Clear chat and buyer memory
    // --------------------------------------------------

    const clearChat = () => {

        const freshMessages = [
            CLEARED_MESSAGE
        ];

        setMessages(freshMessages);

        setBuyerProfile({});

        try {

            window.localStorage.setItem(
                STORAGE_KEY,
                JSON.stringify(freshMessages)
            );

            window.localStorage.removeItem(
                PROFILE_STORAGE_KEY
            );

        } catch {

            // Ignore storage errors.

        }

    };


    // --------------------------------------------------
    // UI
    // --------------------------------------------------

    return (

        <>

            <style>{`

                .chat-launcher {
                    position: fixed;
                    bottom: 28px;
                    right: 28px;
                    width: 62px;
                    height: 62px;
                    border: none;
                    border-radius: 50%;
                    background: #174b38;
                    color: white;
                    display: grid;
                    place-items: center;
                    cursor: pointer;
                    z-index: 1000;
                    box-shadow: 0 8px 28px rgba(20,65,45,.28);
                }

                .chat-launcher:hover {
                    background: #246b4d;
                    transform: translateY(-2px);
                }

                .chat-window {
                    position: fixed;
                    right: 28px;
                    bottom: 105px;
                    width: 380px;
                    height: 540px;
                    max-height: calc(100vh - 130px);
                    background: white;
                    border-radius: 18px;
                    box-shadow: 0 15px 55px rgba(0,0,0,.2);
                    display: flex;
                    flex-direction: column;
                    overflow: hidden;
                    z-index: 999;
                    border: 1px solid #e4ebe5;
                }

                .chat-header {
                    background: #174b38;
                    color: white;
                    padding: 19px;
                    display: flex;
                    align-items: center;
                    justify-content: space-between;
                }

                .chat-header-left {
                    display: flex;
                    align-items: center;
                    gap: 11px;
                }

                .chat-avatar {
                    width: 39px;
                    height: 39px;
                    background: rgba(255,255,255,.15);
                    border-radius: 12px;
                    display: grid;
                    place-items: center;
                }

                .chat-header h3 {
                    margin: 0;
                    font-size: 16px;
                }

                .chat-header p {
                    margin: 4px 0 0;
                    color: #c6e3d2;
                    font-size: 11px;
                }

                .chat-header-actions {
                    display: flex;
                    gap: 9px;
                }

                .chat-header button {
                    background: transparent;
                    color: white;
                    border: none;
                    cursor: pointer;
                    padding: 5px;
                }

                .chat-messages {
                    flex: 1;
                    overflow-y: auto;
                    padding: 17px 14px;
                    background: #f7faf7;
                    display: flex;
                    flex-direction: column;
                    gap: 15px;
                }

                .chat-row {
                    display: flex;
                    align-items: flex-start;
                    gap: 8px;
                }

                .chat-row.user {
                    flex-direction: row-reverse;
                }

                .chat-small-avatar {
                    width: 29px;
                    height: 29px;
                    flex-shrink: 0;
                    border-radius: 50%;
                    background: #e1eee5;
                    color: #174b38;
                    display: grid;
                    place-items: center;
                }

                .chat-bubble {
                    max-width: 82%;
                    padding: 11px 13px;
                    border-radius: 13px;
                    background: white;
                    color: #26382e;
                    font-size: 13px;
                    line-height: 1.65;
                    white-space: pre-wrap;
                    overflow-wrap: anywhere;
                    border: 1px solid #e9eee9;
                }

                .chat-row.user .chat-bubble {
                    background: #174b38;
                    color: white;
                    border: none;
                    border-radius: 13px 13px 3px 13px;
                }

                .chat-row:not(.user) .chat-bubble {
                    border-radius: 3px 13px 13px 13px;
                }

                .chat-typing {
                    display: flex;
                    align-items: center;
                    gap: 8px;
                    color: #718176;
                    font-size: 12px;
                    padding: 5px;
                }

                .chat-input-area {
                    padding: 13px;
                    border-top: 1px solid #e9eee9;
                    background: white;
                }

                .chat-form {
                    display: flex;
                    align-items: center;
                    gap: 8px;
                }

                .chat-form input {
                    flex: 1;
                    min-width: 0;
                    height: 44px;
                    border: 1px solid #dce6dd;
                    background: #f9fbf9;
                    border-radius: 10px;
                    padding: 0 12px;
                    outline: none;
                    font-size: 13px;
                }

                .chat-form input:focus {
                    border-color: #39805b;
                }

                .chat-send {
                    width: 44px;
                    height: 44px;
                    flex-shrink: 0;
                    border: none;
                    border-radius: 10px;
                    background: #174b38;
                    color: white;
                    display: grid;
                    place-items: center;
                    cursor: pointer;
                }

                .chat-send:disabled {
                    opacity: .5;
                    cursor: not-allowed;
                }

                .chat-disclaimer {
                    text-align: center;
                    color: #929d95;
                    font-size: 10px;
                    margin: 9px 0 0;
                }

                @media(max-width: 480px) {

                    .chat-window {
                        right: 10px;
                        bottom: 88px;
                        width: calc(100vw - 20px);
                        height: min(540px, calc(100vh - 110px));
                    }

                    .chat-launcher {
                        right: 18px;
                        bottom: 18px;
                    }

                }

            `}</style>


            {/* Chat launcher */}

            <button
                className="chat-launcher"
                onClick={() => setIsOpen(!isOpen)}
                aria-label="Open EstateAI Assistant"
            >

                {isOpen
                    ? <X size={25} />
                    : <MessageCircle size={27} />
                }

            </button>


            {/* Chat window */}

            <AnimatePresence>

                {isOpen && (

                    <motion.div

                        className="chat-window"

                        initial={{
                            opacity: 0,
                            y: 25,
                            scale: 0.95
                        }}

                        animate={{
                            opacity: 1,
                            y: 0,
                            scale: 1
                        }}

                        exit={{
                            opacity: 0,
                            y: 20,
                            scale: 0.95
                        }}

                        transition={{
                            duration: 0.2
                        }}

                    >

                        {/* Header */}

                        <div className="chat-header">

                            <div className="chat-header-left">

                                <div className="chat-avatar">
                                    <Sparkles size={21} />
                                </div>

                                <div>

                                    <h3>
                                        EstateAI Assistant
                                    </h3>

                                    <p>
                                        Real Estate AI Advisor
                                    </p>

                                </div>

                            </div>


                            <div className="chat-header-actions">

                                <button
                                    onClick={clearChat}
                                    title="Clear chat"
                                >
                                    <Trash2 size={17} />
                                </button>

                                <button
                                    onClick={() => setIsOpen(false)}
                                    title="Close"
                                >
                                    <X size={20} />
                                </button>

                            </div>

                        </div>


                        {/* Messages */}

                        <div className="chat-messages">

                            {messages.map((item, index) => (

                                <div

                                    key={index}

                                    className={`chat-row ${
                                        item.role === "user"
                                            ? "user"
                                            : ""
                                    }`}

                                >

                                    <div className="chat-small-avatar">

                                        {item.role === "user"
                                            ? <User size={16} />
                                            : <Bot size={16} />
                                        }

                                    </div>

                                    <div className="chat-bubble">
                                        {item.content}
                                    </div>

                                </div>

                            ))}


                            {/* Typing indicator */}

                            {loading && (

                                <div className="chat-typing">

                                    <LoaderCircle
                                        size={16}
                                        className="chat-spinner"
                                    />

                                    EstateAI is thinking...

                                </div>

                            )}

                            <div ref={bottomRef} />

                        </div>


                        {/* Input area */}

                        <div className="chat-input-area">

                            <form
                                className="chat-form"
                                onSubmit={sendMessage}
                            >

                                <input

                                    type="text"

                                    value={message}

                                    onChange={(e) =>
                                        setMessage(e.target.value)
                                    }

                                    placeholder="Ask about property prices..."

                                    disabled={loading}

                                />


                                <button

                                    className="chat-send"

                                    type="submit"

                                    disabled={
                                        loading ||
                                        !message.trim()
                                    }

                                    aria-label="Send message"

                                >

                                    <Send size={18} />

                                </button>

                            </form>


                            <p className="chat-disclaimer">

                                AI estimates may vary. Verify property details independently.

                            </p>

                        </div>

                    </motion.div>

                )}

            </AnimatePresence>

        </>

    );

}


export default ChatWidget;
