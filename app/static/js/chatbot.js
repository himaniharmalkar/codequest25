// chatbot.js - CodeQuest Chatbot Widget
// Save this as 'chatbot.js' in your project root folder

(function() {
    // Inject CSS styles
    const chatbotCSS = `
        /* Chatbot Widget Styles */
        .chatbot-widget {
            position: fixed;
            bottom: 80px;
            right: 20px;
            z-index: 9999;
            font-family: 'Arial', sans-serif;
        }

        .chatbot-button {
            width: 60px;
            height: 60px;
            border-radius: 50%;
            background: linear-gradient(135deg, #007bff, #0056b3);
            border: none;
            cursor: pointer;
            box-shadow: 0 4px 12px rgba(0, 123, 255, 0.3);
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.3s ease;
            animation: chatbot-pulse 2s infinite;
        }

        .chatbot-button:hover {
            transform: scale(1.1);
            box-shadow: 0 6px 16px rgba(0, 123, 255, 0.4);
        }

        .chatbot-button svg {
            width: 24px;
            height: 24px;
            fill: white;
        }

        @keyframes chatbot-pulse {
            0% {
                box-shadow: 0 4px 12px rgba(0, 123, 255, 0.3);
            }
            50% {
                box-shadow: 0 4px 12px rgba(0, 123, 255, 0.5), 0 0 0 10px rgba(0, 123, 255, 0.1);
            }
            100% {
                box-shadow: 0 4px 12px rgba(0, 123, 255, 0.3);
            }
        }

        .chatbot-container {
            position: absolute;
            bottom: 80px;
            right: 0;
            width: 350px;
            height: 500px;
            background: white;
            border-radius: 15px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
            display: none;
            flex-direction: column;
            overflow: hidden;
            animation: chatbot-slideUp 0.3s ease;
        }

        @keyframes chatbot-slideUp {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .chatbot-container.active {
            display: flex;
        }

        .chatbot-header {
            background: linear-gradient(135deg, #007bff, #0056b3);
            color: white;
            padding: 15px 20px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }

        .chatbot-header h3 {
            margin: 0;
            font-size: 16px;
            font-weight: 600;
        }

        .chatbot-status {
            display: flex;
            align-items: center;
            font-size: 12px;
        }

        .chatbot-status-dot {
            width: 8px;
            height: 8px;
            background: #4CAF50;
            border-radius: 50%;
            margin-right: 5px;
            animation: chatbot-blink 1.5s infinite;
        }

        @keyframes chatbot-blink {
            0%, 50% { opacity: 1; }
            51%, 100% { opacity: 0.3; }
        }

        .chatbot-close-btn {
            background: none;
            border: none;
            color: white;
            cursor: pointer;
            font-size: 18px;
            padding: 0;
            width: 20px;
            height: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .chatbot-messages {
            flex: 1;
            padding: 20px;
            overflow-y: auto;
            background: #f8f9fa;
        }

        .chatbot-message {
            margin-bottom: 15px;
            display: flex;
            align-items: flex-start;
        }

        .chatbot-message.user {
            justify-content: flex-end;
        }

        .chatbot-message.bot {
            justify-content: flex-start;
        }

        .chatbot-message-content {
            max-width: 80%;
            padding: 12px 16px;
            border-radius: 18px;
            font-size: 14px;
            line-height: 1.4;
        }

        .chatbot-message.user .chatbot-message-content {
            background: #007bff;
            color: white;
            border-bottom-right-radius: 5px;
        }

        .chatbot-message.bot .chatbot-message-content {
            background: white;
            color: #333;
            border: 1px solid #e9ecef;
            border-bottom-left-radius: 5px;
        }

        .chatbot-bot-avatar {
            width: 32px;
            height: 32px;
            background: linear-gradient(135deg, #007bff, #0056b3);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-right: 8px;
            flex-shrink: 0;
        }

        .chatbot-bot-avatar svg {
            width: 16px;
            height: 16px;
            fill: white;
        }

        .chatbot-input {
            border-top: 1px solid #e9ecef;
            padding: 15px 20px;
            background: white;
        }

        .chatbot-input-group {
            display: flex;
            align-items: center;
            background: #f8f9fa;
            border-radius: 25px;
            padding: 5px;
        }

        .chatbot-input input {
            flex: 1;
            border: none;
            outline: none;
            padding: 10px 15px;
            background: transparent;
            font-size: 14px;
        }

        .chatbot-input input::placeholder {
            color: #999;
        }

        .chatbot-send-btn {
            width: 35px;
            height: 35px;
            border: none;
            background: #007bff;
            color: white;
            border-radius: 50%;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: background 0.3s ease;
        }

        .chatbot-send-btn:hover {
            background: #0056b3;
        }

        .chatbot-send-btn:disabled {
            background: #ccc;
            cursor: not-allowed;
        }

        .chatbot-send-btn svg {
            width: 16px;
            height: 16px;
            fill: currentColor;
        }

        .chatbot-typing-indicator {
            display: flex;
            align-items: center;
            padding: 12px 16px;
            background: white;
            border: 1px solid #e9ecef;
            border-radius: 18px;
            border-bottom-left-radius: 5px;
            max-width: 80%;
        }

        .chatbot-typing-dots {
            display: flex;
            gap: 4px;
        }

        .chatbot-typing-dot {
            width: 6px;
            height: 6px;
            background: #999;
            border-radius: 50%;
            animation: chatbot-typing 1.5s infinite;
        }

        .chatbot-typing-dot:nth-child(2) {
            animation-delay: 0.3s;
        }

        .chatbot-typing-dot:nth-child(3) {
            animation-delay: 0.6s;
        }

        @keyframes chatbot-typing {
            0%, 60%, 100% { opacity: 0.3; }
            30% { opacity: 1; }
        }

        .chatbot-quick-replies {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 10px;
        }

        .chatbot-quick-reply {
            background: #e3f2fd;
            color: #1976d2;
            border: 1px solid #bbdefb;
            padding: 8px 12px;
            border-radius: 15px;
            font-size: 12px;
            cursor: pointer;
            transition: all 0.3s ease;
        }

        .chatbot-quick-reply:hover {
            background: #bbdefb;
            transform: translateY(-1px);
        }

        /* Responsive Design */
        @media (max-width: 768px) {
            .chatbot-container {
                width: 320px;
                height: 450px;
            }
        }

        @media (max-width: 480px) {
            .chatbot-container {
                width: calc(100vw - 40px);
                right: 20px;
                left: 20px;
                height: 400px;
            }
        }

        /* Custom scrollbar */
        .chatbot-messages::-webkit-scrollbar {
            width: 4px;
        }

        .chatbot-messages::-webkit-scrollbar-track {
            background: transparent;
        }

        .chatbot-messages::-webkit-scrollbar-thumb {
            background: #ddd;
            border-radius: 2px;
        }

        .chatbot-messages::-webkit-scrollbar-thumb:hover {
            background: #bbb;
        }
    `;

    // Inject CSS into the page
    const style = document.createElement('style');
    style.textContent = chatbotCSS;
    document.head.appendChild(style);

    // Chatbot HTML structure
    const chatbotHTML = `
        <div class="chatbot-widget">
            <button class="chatbot-button" id="chatbot-toggle">
                <svg viewBox="0 0 24 24">
                    <path d="M20,2H4A2,2 0 0,0 2,4V22L6,18H20A2,2 0 0,0 22,16V4A2,2 0 0,0 20,2M6,9H18V11H6V9M14,14H6V12H14V14Z"/>
                </svg>
            </button>

            <div class="chatbot-container" id="chatbot-container">
                <div class="chatbot-header">
                    <div>
                        <h3>CodeQuest Assistant</h3>
                        <div class="chatbot-status">
                            <div class="chatbot-status-dot"></div>
                            Online
                        </div>
                    </div>
                    <button class="chatbot-close-btn" id="chatbot-close">×</button>
                </div>

                <div class="chatbot-messages" id="chatbot-messages">
                    <div class="chatbot-message bot">
                        <div class="chatbot-bot-avatar">
                            <svg viewBox="0 0 24 24">
                                <path d="M12,2A2,2 0 0,1 14,4C14,5.5 13.6,6.9 12.9,8.1C17.2,8.8 20.5,12.3 20.5,16.5C20.5,17.8 20.2,19 19.7,20H16.7C17.2,19 17.5,17.8 17.5,16.5C17.5,13.5 15.6,11 12.9,10.3C13.6,11.2 14,12.3 14,13.5V15.5C14,16.9 13.1,18 12,18C10.9,18 10,16.9 10,15.5V13.5C10,12.3 10.4,11.2 11.1,10.3C8.4,11 6.5,13.5 6.5,16.5C6.5,17.8 6.8,19 7.3,20H4.3C3.8,19 3.5,17.8 3.5,16.5C3.5,12.3 6.8,8.8 11.1,8.1C10.4,6.9 10,5.5 10,4C10,2.9 10.9,2 12,2Z"/>
                            </svg>
                        </div>
                        <div class="chatbot-message-content">
                            Hi! I'm your CodeQuest assistant. How can I help you today?
                            <div class="chatbot-quick-replies">
                                <div class="chatbot-quick-reply" onclick="window.codeQuestChatbot.sendQuickReply('How do I start a test?')">How do I start a test?</div>
                                <div class="chatbot-quick-reply" onclick="window.codeQuestChatbot.sendQuickReply('What programming languages are available?')">Available languages</div>
                                <div class="chatbot-quick-reply" onclick="window.codeQuestChatbot.sendQuickReply('How does adaptive testing work?')">Adaptive testing</div>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="chatbot-input">
                    <div class="chatbot-input-group">
                        <input type="text" id="chatbot-input" placeholder="Type your message...">
                        <button class="chatbot-send-btn" id="chatbot-send-btn">
                            <svg viewBox="0 0 24 24">
                                <path d="M2,21L23,12L2,3V10L17,12L2,14V21Z"/>
                            </svg>
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;

    // CodeQuest Chatbot Class
    class CodeQuestChatbot {
        constructor() {
            this.isOpen = false;
            this.isTyping = false;
            this.responses = {
                // General greetings
                'hello|hi|hey|good morning|good afternoon|good evening': [
                    "Hello! Welcome to CodeQuest! I'm here to help you with any questions about our programming test series.",
                    "Hi there! Ready to boost your programming skills? How can I assist you today?",
                    "Hey! Great to see you on CodeQuest. What would you like to know about our platform?"
                ],

                // About CodeQuest
                'what is codequest|about codequest|tell me about|platform': [
                    "CodeQuest is an AI-powered platform offering personalized programming test series. We help you improve your Java, Python, and C++ skills through adaptive testing and detailed analytics."
                ],

                // Starting tests
                'how to start|start test|begin test|take test': [
                    "Starting a test is easy! Navigate to any test series page (Java, Python, or C++) and click on your desired difficulty level: Basic, Intermediate, or Advanced. Note that higher levels unlock after completing previous ones with at least 70% score."
                ],

                // Programming languages
                'languages|programming languages|what languages|available languages': [
                    "We currently offer test series for three popular programming languages:\n• Java - Object-oriented programming\n• Python - Versatile and beginner-friendly\n• C++ - System programming and competitive coding\n\nEach language has Basic, Intermediate, and Advanced levels."
                ],

                // Adaptive testing
                'adaptive|adaptive testing|how does it work|ai powered': [
                    "Our adaptive testing system analyzes your performance and generates personalized questions:\n\n1. Start with 10 questions at your level\n2. AI analyzes your weak areas\n3. Next set focuses on topics you struggled with\n4. Complete 5 sets (50 questions total)\n5. Get detailed analytics and recommendations"
                ],

                // Levels and progression
                'levels|basic|intermediate|advanced|unlock|progression': [
                    "Our test series has 3 levels:\n\n🟢 Basic: Always available, covers fundamentals\n🟡 Intermediate: Unlocks after scoring 35+ on Basic\n🔴 Advanced: Unlocks after scoring 35+ on Intermediate\n\nYou need 70% (35/50 questions) to unlock the next level."
                ],

                // Scoring and analytics
                'score|scoring|analytics|results|performance': [
                    "After each test, you'll receive:\n• Overall score (out of 50 questions)\n• Topic-wise performance breakdown\n• Visual charts and graphs\n• Personalized recommendations\n• Weak areas identification\n\nPass mark is 70% (35 correct answers) to unlock next level."
                ],

                // Contact and support
                'contact|support|help|email|phone': [
                    "Need help? Reach out to us:\n📧 Email: support@codequest.in\n📞 Phone: +91 91 0001 8780\n\nWe're here to help you succeed in your programming journey!"
                ],

                // Pricing
                'price|cost|free|pricing|payment': [
                    "Great news! All our test series are completely FREE! 🎉\n\nYou get access to:\n• All programming languages\n• All difficulty levels\n• Unlimited attempts\n• Detailed analytics\n• AI-powered feedback\n\nNo hidden costs, just quality learning!"
                ],

                // Features
                'features|what can i do|capabilities': [
                    "CodeQuest offers amazing features:\n\n✅ Personalized test series\n✅ AI-powered adaptive questions\n✅ Comprehensive analytics\n✅ Interactive learning\n✅ Progress tracking\n✅ Certification\n✅ Real-time feedback\n✅ Mobile-friendly interface"
                ],

                // Time and duration
                'time|duration|how long|timer': [
                    "Each test session:\n⏱️ Duration: 15 minutes total\n📝 Questions: 50 questions (5 sets of 10)\n⚡ Adaptive: Questions adjust based on your performance\n🔄 Retake: Unlimited attempts allowed"
                ],

                // Technical issues
                'problem|issue|error|bug|not working': [
                    "Sorry to hear you're having issues! Here are some quick fixes:\n\n1. Refresh your browser\n2. Clear cache and cookies\n3. Try a different browser\n4. Check your internet connection\n\nIf problems persist, contact us at support@codequest.in"
                ],

                // Java specific
                'java|java test|java programming': [
                    "Our Java test series covers:\n\n📚 Basic: Variables, Data Types, Control Flow, Methods\n📖 Intermediate: OOP, Inheritance, Exception Handling, Collections\n📗 Advanced: Multithreading, Streams API, Design Patterns\n\nReady to test your Java skills?"
                ],

                // Python specific
                'python|python test|python programming': [
                    "Our Python test series includes:\n\n🐍 Basic: Variables, Control Flow, Functions, Lists & Strings\n🐍 Intermediate: OOP, File Handling, Exception Handling, Modules\n🐍 Advanced: Decorators, Generators, Context Managers, Metaclasses\n\nStart your Python journey today!"
                ],

                // C++ specific
                'c\\+\\+|cpp|c plus plus|c++ test': [
                    "Our C++ test series covers:\n\n⚡ Basic: Variables, Control Flow, Functions, Arrays\n⚡ Intermediate: OOP, Pointers, Exception Handling, Templates\n⚡ Advanced: Smart Pointers, Move Semantics, Lambda Expressions, STL\n\nMaster C++ with our comprehensive tests!"
                ],

                // Certification
                'certificate|certification|credential': [
                    "Yes! You can earn certificates based on your performance:\n\n🏆 Complete any level with 70%+ score\n📜 Download digital certificates\n💼 Showcase your skills to employers\n📊 Certificates include your score and topics mastered"
                ],

                // Thanks
                'thank you|thanks|appreciate': [
                    "You're very welcome! Happy to help you on your coding journey. Good luck with your tests! 🚀",
                    "My pleasure! Feel free to ask if you need any more help. Keep coding! 💻"
                ],

                // Goodbye
                'bye|goodbye|see you|exit': [
                    "Goodbye! Best of luck with your programming tests. Remember, practice makes perfect! 👋",
                    "See you later! Happy coding and feel free to reach out anytime! 🎯"
                ]
            };

            this.init();
        }

        init() {
            // Inject HTML into the page
            document.body.insertAdjacentHTML('beforeend', chatbotHTML);
            this.bindEvents();
        }

        bindEvents() {
            const toggleBtn = document.getElementById('chatbot-toggle');
            const closeBtn = document.getElementById('chatbot-close');
            const sendBtn = document.getElementById('chatbot-send-btn');
            const input = document.getElementById('chatbot-input');

            toggleBtn.addEventListener('click', () => this.toggleChat());
            closeBtn.addEventListener('click', () => this.closeChat());
            sendBtn.addEventListener('click', () => this.sendMessage());
            input.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') this.sendMessage();
            });
        }

        toggleChat() {
            const container = document.getElementById('chatbot-container');
            this.isOpen = !this.isOpen;
            
            if (this.isOpen) {
                container.classList.add('active');
                document.getElementById('chatbot-input').focus();
            } else {
                container.classList.remove('active');
            }
        }

        closeChat() {
            const container = document.getElementById('chatbot-container');
            container.classList.remove('active');
            this.isOpen = false;
        }

        sendMessage() {
            const input = document.getElementById('chatbot-input');
            const message = input.value.trim();

            if (message) {
                this.addMessage(message, 'user');
                input.value = '';
                this.showTyping();
                
                setTimeout(() => {
                    this.hideTyping();
                    this.processMessage(message);
                }, 1000 + Math.random() * 1000);
            }
        }

        sendQuickReply(message) {
            this.addMessage(message, 'user');
            this.showTyping();
            
            setTimeout(() => {
                this.hideTyping();
                this.processMessage(message);
            }, 800);
        }

        addMessage(content, sender) {
            const messagesContainer = document.getElementById('chatbot-messages');
            const messageDiv = document.createElement('div');
            messageDiv.className = `chatbot-message ${sender}`;

            if (sender === 'bot') {
                messageDiv.innerHTML = `
                    <div class="chatbot-bot-avatar">
                        <svg viewBox="0 0 24 24">
                            <path d="M12,2A2,2 0 0,1 14,4C14,5.5 13.6,6.9 12.9,8.1C17.2,8.8 20.5,12.3 20.5,16.5C20.5,17.8 20.2,19 19.7,20H16.7C17.2,19 17.5,17.8 17.5,16.5C17.5,13.5 15.6,11 12.9,10.3C13.6,11.2 14,12.3 14,13.5V15.5C14,16.9 13.1,18 12,18C10.9,18 10,16.9 10,15.5V13.5C10,12.3 10.4,11.2 11.1,10.3C8.4,11 6.5,13.5 6.5,16.5C6.5,17.8 6.8,19 7.3,20H4.3C3.8,19 3.5,17.8 3.5,16.5C3.5,12.3 6.8,8.8 11.1,8.1C10.4,6.9 10,5.5 10,4C10,2.9 10.9,2 12,2Z"/>
                        </svg>
                    </div>
                    <div class="chatbot-message-content">${content.replace(/\n/g, '<br>')}</div>
                `;
            } else {
                messageDiv.innerHTML = `<div class="chatbot-message-content">${content}</div>`;
            }

            messagesContainer.appendChild(messageDiv);
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
        }

        showTyping() {
            const messagesContainer = document.getElementById('chatbot-messages');
            const typingDiv = document.createElement('div');
            typingDiv.className = 'chatbot-message bot typing';
            typingDiv.innerHTML = `
                <div class="chatbot-bot-avatar">
                    <svg viewBox="0 0 24 24">
                        <path d="M12,2A2,2 0 0,1 14,4C14,5.5 13.6,6.9 12.9,8.1C17.2,8.8 20.5,12.3 20.5,16.5C20.5,17.8 20.2,19 19.7,20H16.7C17.2,19 17.5,17.8 17.5,16.5C17.5,13.5 15.6,11 12.9,10.3C13.6,11.2 14,12.3 14,13.5V15.5C14,16.9 13.1,18 12,18C10.9,18 10,16.9 10,15.5V13.5C10,12.3 10.4,11.2 11.1,10.3C8.4,11 6.5,13.5 6.5,16.5C6.5,17.8 6.8,19 7.3,20H4.3C3.8,19 3.5,17.8 3.5,16.5C3.5,12.3 6.8,8.8 11.1,8.1C10.4,6.9 10,5.5 10,4C10,2.9 10.9,2 12,2Z"/>
                    </svg>
                </div>
                <div class="chatbot-typing-indicator">
                    <div class="chatbot-typing-dots">
                        <div class="chatbot-typing-dot"></div>
                        <div class="chatbot-typing-dot"></div>
                        <div class="chatbot-typing-dot"></div>
                    </div>
                </div>
            `;

            messagesContainer.appendChild(typingDiv);
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
            this.isTyping = true;
        }

        hideTyping() {
            const typingElement = document.querySelector('.chatbot-message.typing');
            if (typingElement) {
                typingElement.remove();
            }
            this.isTyping = false;
        }

        processMessage(message) {
            const lowerMessage = message.toLowerCase();
            let response = "I'm sorry, I didn't understand that. Could you please rephrase your question? You can ask me about:\n\n• How to start tests\n• Programming languages available\n• Adaptive testing features\n• Scoring and analytics\n• Contact information\n• Pricing details";

            for (const [pattern, responses] of Object.entries(this.responses)) {
                const regex = new RegExp(pattern, 'i');
                if (regex.test(lowerMessage)) {
                    const responseArray = Array.isArray(responses) ? responses : [responses];
                    response = responseArray[Math.floor(Math.random() * responseArray.length)];
                    break;
                }
            }

            this.addMessage(response, 'bot');
        }
    }

    // Initialize chatbot when DOM is loaded
    function initializeChatbot() {
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', function() {
                window.codeQuestChatbot = new CodeQuestChatbot();
            });
        } else {
            window.codeQuestChatbot = new CodeQuestChatbot();
        }
    }

    // Initialize the chatbot
    initializeChatbot();
})();