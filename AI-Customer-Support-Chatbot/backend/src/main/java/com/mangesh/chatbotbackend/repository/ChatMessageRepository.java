
package com.mangesh.chatbotbackend.repository;

import com.mangesh.chatbotbackend.entity.ChatMessage;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface ChatMessageRepository
        extends JpaRepository<ChatMessage, Long> {

    List<ChatMessage> findTop10ByCustomerIdOrderByCreatedAtDesc(Long customerId);

    List<ChatMessage> findByCustomerIdOrderByCreatedAtAsc(Long customerId);
}
