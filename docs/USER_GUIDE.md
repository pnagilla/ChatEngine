# Chat Engine User Guide

Welcome to Chat Engine! This guide will help you get the most out of your AI chat experience.

## Getting Started

### First Steps

1. **Access the Application**
   - Open your browser and navigate to `http://localhost:5173`
   - You'll be greeted with the login screen

2. **Create an Account / Log In**
   - Register with your email and password
   - Or use the demo login for testing

3. **Start Your First Conversation**
   - Click the "New Conversation" button
   - Type your message and press Enter or click Send

## Features

### Conversations

#### Creating Conversations
- Click the **+ New Conversation** button in the sidebar
- Each conversation maintains its own context and history

#### Managing Conversations
- Click on any conversation in the sidebar to switch to it
- Conversations are automatically saved
- Recent conversations appear at the top

#### Deleting Conversations
- Hover over a conversation and click the delete icon
- Deleted conversations cannot be recovered

### Messaging

#### Sending Messages
- Type your message in the input box
- Press **Enter** to send (Shift+Enter for new line)
- Or click the Send button

#### Message Features
- **Markdown Support**: Use markdown formatting in your messages
  - `**bold**` for **bold text**
  - `*italic*` for *italic text*
  - `` `code` `` for inline code
  - ` ```language` for code blocks

#### Code Blocks
- Code is automatically highlighted with syntax support
- Click the copy button to copy code to clipboard
- Supports 200+ programming languages

### AI Models

#### Automatic Model Selection
- The system automatically selects the best model for your query
- Based on factors like:
  - Query complexity
  - Topic (coding, creative writing, etc.)
  - Required capabilities

#### Manual Model Selection
- Click the model selector to choose a specific model
- Available models:
  - **Llama 3.3 70B**: Best for general questions
  - **Code Llama 34B**: Optimized for programming
  - **Mistral 7B**: Fast responses
  - **Mixtral 8x7B**: Advanced reasoning
  - **Phi-3**: Quick, lightweight responses

### File Uploads

#### Supported File Types
- Images: PNG, JPEG, GIF, WebP
- Documents: PDF, DOCX, TXT, Markdown
- Maximum file size: 50MB

#### Uploading Files
1. Click the paperclip icon
2. Select your file
3. The file will be attached to your next message
4. AI will analyze the file content

### Keyboard Shortcuts

- **Enter**: Send message
- **Shift + Enter**: New line
- **Ctrl/Cmd + /**: Focus message input
- **Esc**: Close modals

### Settings

#### Theme
- **Light Mode**: Bright, clean interface
- **Dark Mode**: Easy on the eyes
- **Auto**: Matches system preference

#### UI Density
- **Compact**: Maximum information density
- **Comfortable**: Balanced spacing (default)
- **Spacious**: Relaxed layout

## Tips & Best Practices

### Getting Better Responses

1. **Be Specific**
   - Provide context and details
   - Break complex questions into parts

2. **Use Proper Formatting**
   - Code blocks for code
   - Lists for multiple items
   - Clear structure helps AI understand

3. **Iterate**
   - Ask follow-up questions
   - Request clarification
   - Refine based on responses

### Conversation Organization

1. **Use Descriptive Titles**
   - Rename conversations to reflect their content
   - Makes finding conversations easier

2. **Archive Old Conversations**
   - Keep your sidebar clean
   - Archived conversations are still searchable

3. **Start Fresh When Needed**
   - New topics deserve new conversations
   - Prevents context confusion

## Common Use Cases

### Code Development
```
You: Write a Python function to calculate fibonacci numbers
AI: [Provides code with explanation]
You: Can you add memoization to optimize it?
AI: [Provides optimized version]
```

### Research & Learning
```
You: Explain quantum computing in simple terms
AI: [Provides explanation]
You: What are the practical applications?
AI: [Lists applications]
```

### Creative Writing
```
You: Help me write a story about a time-traveling detective
AI: [Provides story outline or beginning]
You: Continue the story from here...
AI: [Continues narrative]
```

### Data Analysis
```
You: [Uploads CSV file] Analyze this sales data
AI: [Provides insights and analysis]
You: Create a summary report
AI: [Generates report]
```

## Troubleshooting

### Messages Not Sending
- Check internet connection
- Refresh the page
- Verify WebSocket connection in browser console

### Slow Responses
- Model may be loading (first time)
- Server may be under load
- Try a faster model like Mistral 7B

### File Upload Fails
- Check file size (max 50MB)
- Verify file type is supported
- Ensure sufficient storage space

## Privacy & Security

### Data Handling
- Conversations are stored securely
- Files are encrypted at rest
- Sessions expire after 7 days

### Account Security
- Use strong passwords (min 12 characters)
- Enable two-factor authentication (if available)
- Log out on shared devices

## Getting Help

- **In-App Help**: Click the help icon
- **Documentation**: Check the docs folder
- **GitHub Issues**: Report bugs and request features
- **Community**: Join discussions

## What's Next?

- Explore different AI models
- Try file uploads
- Experiment with markdown formatting
- Share your feedback!

---

**Happy Chatting!** 🚀
