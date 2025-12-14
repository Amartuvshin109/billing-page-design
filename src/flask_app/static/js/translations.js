// Translations object
const translations = {
    en: {
        asteriskBilling: 'Asterisk Billing',
        systemSubtitle: 'Billing System',
        login: 'Login',
        logout: 'Logout',
        userLogin: 'User Login',
        enterCredentials: 'Enter your phone number and password',
        phoneNumber: 'Phone Number',
        password: 'Password',
        backToHome: 'Back to Home',
        secureLogin: 'Secure and safe login',
        heroTitle: 'Asterisk Billing System',
        heroDesc: 'Track calls, SMS, and balance usage all in one place.',
        loginButton: 'User Login',
        features: 'Key Features',
        featuresSubtitle: 'All services for users',
        callHistory: 'Call History',
        callHistoryDesc: 'Detailed information on all calls',
        smsHistory: 'SMS History',
        smsHistoryDesc: 'Sent message records',
        balanceInfo: 'Balance Information',
        balanceInfoDesc: 'Balance and usage',
        accountTypes: 'Prepaid and Postpaid',
        accountTypesDesc: 'Support for all account types',
        footerText: '© 2025 Asterisk Billing System — Thesis Demo',
        accountId: 'Account ID',
        prepaid: 'Prepaid',
        postpaid: 'Postpaid',
        balance: 'Balance',
        totalCallCost: 'Total Call Cost (30 days)',
        totalSmsCost: 'Total SMS Cost (30 days)',
        tariffInfo: 'Tariff Information',
        currentBalance: 'Current Balance',
        pricePerMinute: 'Per Minute',
        pricePerSms: 'Per SMS',
        callHistoryTab: 'Call History',
        smsHistoryTab: 'SMS History',
        rechargeHistoryTab: 'Recharge History',
        date: 'Date',
        number: 'Number',
        duration: 'Duration (sec)',
        cost: 'Cost (₮)',
        status: 'Status',
        quantity: 'Quantity',
        amount: 'Amount (₮)',
        paymentMethod: 'Payment Method',
        userInfo: 'User Information',
        paymentDetails: 'Payment Details',
        settings: 'Settings',
        email: 'Email',
        registeredDate: 'Registered Date',
        accountStatus: 'Account Status',
        active: 'Active',
        prepaidBalance: 'Balance',
        prepaidBalanceDesc: 'Pre-recharged',
        postpaidBalance: 'Current Bill',
        postpaidBalanceDesc: 'Always available',
        postpaidUsed: 'Used This Month (30 days)',
        postpaidApprovedLimit: 'Approved Limit',
        postpaidRemainingLimit: 'Remaining Limit',
        prepaidCallRule: 'Calls',
        prepaidCallRuleDesc: 'When Balance > 0',
        prepaidSmsRule: 'SMS',
        prepaidSmsRuleDesc: 'When Balance > 0',
        postpaidCallRule: 'Calls',
        postpaidCallRuleDesc: 'Until limit reached',
        postpaidSmsRule: 'SMS',
        postpaidSmsRuleDesc: 'Until limit reached',
        postpaidLimit: 'Credit Limit',
        postpaidLimitDesc: 'Maximum allowed usage',
        prepaidLimit: 'Limit',
        prepaidLimitDesc: 'Service stops when balance depletes',
        paymentHistoryTab: 'Payment History',
        rechargedAmount: 'Recharged',
        billedAmount: 'Billed',
        spentAmount: 'Spent',
        remainingBalance: 'Remaining',
        paidStatus: 'Paid',
        unpaidStatus: 'Unpaid',
    },
    mn: {
        asteriskBilling: 'Asterisk Billing',
        systemSubtitle: 'Төлбөрийн Систем',
        login: 'Нэвтрэх',
        logout: 'Гарах',
        userLogin: 'Хэрэглэгч нэвтрэх',
        enterCredentials: 'Утасны дугаар болон нууц үгээ оруулна уу',
        phoneNumber: 'Утасны дугаар',
        password: 'Нууц үг',
        backToHome: 'Нүүр хуудас руу буцах',
        secureLogin: 'Найдвартай, аюулгүй нэвтрэх',
        heroTitle: 'Asterisk Billing систем',
        heroDesc: 'Дуудлага, SMS, балансын хэрэглээгээ нэг дороос хянах боломжтой.',
        loginButton: 'Хэрэглэгч нэвтрэх',
        features: 'Үндсэн боломжууд',
        featuresSubtitle: 'Хэрэглэгчдэд зориулсан бүх үйлчилгээ',
        callHistory: 'Дуудлагын түүх',
        callHistoryDesc: 'Бүх дуудлагын дэлгэрэнгүй мэдээлэл',
        smsHistory: 'SMS түүх',
        smsHistoryDesc: 'Илгээсэн мессежийн бүртгэл',
        balanceInfo: 'Балансын мэдээлэл',
        balanceInfoDesc: 'Үлдэгдэл болон зарцуулалт',
        accountTypes: 'Урьдчилсан болон дараа төлбөрт',
        accountTypesDesc: 'Аль ч төрлийн данс дэмжинэ',
        footerText: '© 2025 Asterisk Billing System — Thesis Demo',
        accountId: 'Данс ID',
        prepaid: 'Урьдчилсан төлбөрт',
        postpaid: 'Дараа төлбөрт',
        balance: 'Үлдэгдэл',
        totalCallCost: 'Дуудлагын төлбөр (30 хоног)',
        totalSmsCost: 'SMS төлбөр (30 хоног)',
        tariffInfo: 'Тарифын мэдээлэл',
        currentBalance: 'Одоогийн үлдэгдэл',
        pricePerMinute: 'Минут тутамд',
        pricePerSms: 'SMS тутамд',
        callHistoryTab: 'Дуудлагын түүх',
        smsHistoryTab: 'SMS түүх',
        rechargeHistoryTab: 'Цэнэглэлтийн түүх',
        date: 'Огноо',
        number: 'Дугаар',
        duration: 'Хугацаа (сек)',
        cost: 'Төлбөр (₮)',
        status: 'Төлөв',
        quantity: 'Тоо ширхэг',
        amount: 'Дүн (₮)',
        paymentMethod: 'Төлбөрийн хэрэгсэл',
        userInfo: 'Хэрэглэгчийн Мэдээлэл',
        paymentDetails: 'Төлбөрийн Мэдээлэл',
        settings: 'Тохиргоо',
        email: 'Имэйл',
        registeredDate: 'Бүртгэлдүүлсэн Огноо',
        accountStatus: 'Дансны Төлөв',
        active: 'Идэвхитэй',
        prepaidBalance: 'Үлдэгдэл',
        prepaidBalanceDesc: 'Урьдчилсан цэнэглэлт',
        postpaidBalance: 'Одоогийн Төлбөр',
        postpaidBalanceDesc: 'Үргэлж ашиглах боломжтой',
        postpaidUsed: 'Энэ Сард Зарцуулсан (30 хоног)',
        postpaidApprovedLimit: 'Зөвшөөрөгдсөн Хязгаар',
        postpaidRemainingLimit: 'Үлдэгдэл Хязгаар',
        prepaidCallRule: 'Дуудлага',
        prepaidCallRuleDesc: 'Үлдэгдэл > 0 үед',
        prepaidSmsRule: 'SMS',
        prepaidSmsRuleDesc: 'Үлдэгдэл > 0 үед',
        postpaidCallRule: 'Дуудлага',
        postpaidCallRuleDesc: 'Хязгаарт хүртэл',
        postpaidSmsRule: 'SMS',
        postpaidSmsRuleDesc: 'Хязгаарт хүртэл',
        postpaidLimit: 'Зээлийн Хязгаар',
        postpaidLimitDesc: 'Зөвшөөрөгдсөн дээд хэмжээ',
        prepaidLimit: 'Хязгаар',
        prepaidLimitDesc: 'Үлдэгдэл дуусахад үйлчилгээ зогсоно',
        paymentHistoryTab: 'Төлбөрийн Түүх',
        rechargedAmount: 'Цэнэглэсэн',
        billedAmount: 'Нэхэмжилсэн',
        spentAmount: 'Зарцуулсан',
        remainingBalance: 'Үлдэгдэл',
        paidStatus: 'Төлсөн',
        unpaidStatus: 'Төлөөгүй',
    }
};

// Update translations
function updateTranslations(lang) {
    const elements = document.querySelectorAll('[data-i18n]');
    elements.forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (translations[lang] && translations[lang][key]) {
            el.textContent = translations[lang][key];
        }
    });
    
    // Update language toggle button
    const langToggle = document.getElementById('lang-toggle');
    if (langToggle) {
        langToggle.textContent = lang === 'mn' ? 'EN' : 'MN';
    }
}

// Override global toggleLanguage
function toggleLanguage() {
    const currentLang = localStorage.getItem('language') || 'mn';
    const newLang = currentLang === 'mn' ? 'en' : 'mn';
    localStorage.setItem('language', newLang);
    updateTranslations(newLang);
    
    // Reinitialize Lucide icons after translation update
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
}

// Initialize translations on page load
document.addEventListener('DOMContentLoaded', function() {
    const savedLang = localStorage.getItem('language') || 'mn';
    updateTranslations(savedLang);
});
