
package com.mangesh.chatbotbackend.service;

import com.mangesh.chatbotbackend.entity.ChatMessage;
import com.mangesh.chatbotbackend.repository.ChatMessageRepository;
import com.mangesh.chatbotbackend.repository.CustomerRepository;
import org.springframework.stereotype.Service;
import com.mangesh.chatbotbackend.exception.ResourceNotFoundException;

import java.util.List;


@Service
public class ChatService {

    private final ChatMessageRepository chatMessageRepository;
    private final GroqService groqService;
    private final CustomerRepository customerRepository;

    public ChatService(
            ChatMessageRepository chatMessageRepository,
            GroqService groqService,
            CustomerRepository customerRepository) {

        this.chatMessageRepository = chatMessageRepository;
        this.groqService = groqService;
        this.customerRepository = customerRepository;
    }

    // Send message and get AI response


    public ChatMessage sendMessage(ChatMessage message) {

        // 1. Save user message
        message.setSender("USER");
        chatMessageRepository.save(message);

        // 2. Fetch latest 10 messages
        List<ChatMessage> history =
                chatMessageRepository
                        .findTop10ByCustomerIdOrderByCreatedAtDesc(
                                message.getCustomerId()
                        );

        // 3. Reverse messages into chronological order
        java.util.Collections.reverse(history);

        // 4. Send conversation history to Groq
        String botResponse = groqService.generateResponse(history);

        // 5. Save bot response
        ChatMessage botMessage = new ChatMessage();
        botMessage.setCustomerId(message.getCustomerId());
        botMessage.setMessage(botResponse);
        botMessage.setSender("BOT");

        return chatMessageRepository.save(botMessage);
    }



    // Get conversation history
    public List<ChatMessage> getChatHistory(Long customerId) {

        if (!customerRepository.existsById(customerId)) {
            throw new ResourceNotFoundException(
                    "Customer not found with ID: " + customerId
            );
        }

        return chatMessageRepository
                .findByCustomerIdOrderByCreatedAtAsc(customerId);
    }
}
