
package com.textbookassistant.learning.audit;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

@Service
public class AuditService {

    private static final Logger log =
            LoggerFactory.getLogger(AuditService.class);

    public void logEvent(String event, String details) {
        log.info("AUDIT | event={} | details={}", event, details);
    }

    public void logEvent(String event, Long userId, String details) {
        log.info("AUDIT | event={} | userId={} | details={}",
                event, userId, details);
    }
}
