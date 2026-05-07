
// English / Arabic UI language
const uiTranslations = {
    en: {
        "Student Request": "Student Request",
        "Appointments": "Appointments",
        "Teacher Referral": "Teacher Referral",
        "Staff Login": "Staff Login",
        "Dashboard": "Dashboard",
        "Schedule": "Schedule",
        "Solutions": "Solutions",
        "Activities": "Activities",
        "Logout": "Logout",
        "Admin": "Admin",
        "Translate to Arabic": "Translate to Arabic"
    },
    ar: {
        "Student Request": "طلب طالب",
        "Appointments": "المواعيد",
        "Teacher Referral": "إحالة معلم",
        "Staff Login": "دخول الموظفين",
        "Dashboard": "لوحة التحكم",
        "Schedule": "الجدول",
        "Solutions": "الحلول",
        "Activities": "الأنشطة",
        "Logout": "تسجيل الخروج",
        "Admin": "الإدارة",
        "Translate to Arabic": "ترجمة إلى العربية"
    }
};

function applyBasicLanguage(lang) {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";

    const dict = uiTranslations[lang] || uiTranslations.en;

    document.querySelectorAll("a, button, option, h1, h2, h3, p, span, label, strong, div").forEach((el) => {
        if (el.children.length > 0) return;
        const text = el.textContent.trim();
        if (dict[text]) el.textContent = dict[text];
    });

    localStorage.setItem("rafeeqLang", lang);
}

const languageSelect = document.getElementById("languageSelect");
if (languageSelect) {
    const saved = localStorage.getItem("rafeeqLang") || "en";
    languageSelect.value = saved;
    applyBasicLanguage(saved);

    languageSelect.addEventListener("change", (e) => {
        applyBasicLanguage(e.target.value);
    });
}

// Offline local Arabic helper, not API translation.
// It keeps original text and gives a helpful Arabic reading for common counseling words.
const localArabicDictionary = {
    "student": "طالب",
    "teacher": "معلم",
    "counselor": "مرشد",
    "school": "مدرسة",
    "case": "حالة",
    "request": "طلب",
    "problem": "مشكلة",
    "academic": "أكاديمي",
    "family": "أسري",
    "social": "اجتماعي",
    "behavioral": "سلوكي",
    "psychological": "نفسي",
    "follow": "متابعة",
    "up": "",
    "follow-up": "متابعة",
    "urgent": "طارئ",
    "normal": "طبيعي",
    "help": "مساعدة",
    "support": "دعم",
    "appointment": "موعد",
    "session": "جلسة",
    "feedback": "تغذية راجعة",
    "report": "تقرير",
    "referral": "إحالة",
    "privacy": "خصوصية",
    "private": "خاص",
    "visible": "ظاهر",
    "administration": "الإدارة",
    "bullying": "تنمر",
    "stress": "ضغط",
    "absence": "غياب",
    "absent": "غائب",
    "conflict": "خلاف",
    "class": "حصة",
    "classmates": "زملاء الصف",
    "behavior": "سلوك",
    "change": "تغير",
    "sad": "حزين",
    "angry": "غاضب",
    "anxious": "قلق",
    "afraid": "خائف",
    "needs": "يحتاج",
    "need": "أحتاج",
    "talk": "التحدث",
    "recently": "مؤخرا",
    "frequent": "متكرر",
    "low": "منخفض",
    "medium": "متوسط",
    "high": "مرتفع",
    "risk": "خطر",
    "resolved": "تم الحل",
    "new": "جديد",
    "review": "مراجعة",
    "monitor": "مراقبة",
    "investigate": "تحقق",
    "hallway": "الممر",
    "classroom": "غرفة الصف",
    "cafeteria": "الكافتيريا",
    "playground": "الساحة",
    "online": "إلكتروني",
    "group": "مجموعة"
};

function localTranslateToArabic(text) {
    if (!text || !text.trim()) return "لا يوجد نص للترجمة.";

    // If text already contains Arabic characters, show as original Arabic
    if (/[\u0600-\u06FF]/.test(text)) {
        return "النص الأصلي بالعربية: " + text;
    }

    let cleaned = text.toLowerCase();
    let words = cleaned.match(/[a-zA-Z\-]+|[0-9]+|[^\s]/g) || [];
    let translatedWords = words.map((word) => {
        const key = word.toLowerCase();
        return localArabicDictionary[key] !== undefined ? localArabicDictionary[key] : word;
    }).filter(Boolean);

    return "ترجمة مساعدة بدون API: " + translatedWords.join(" ");
}

function setupTranslateButtons() {
    document.querySelectorAll(".translate-btn").forEach((button) => {
        button.addEventListener("click", () => {
            const block = button.closest(".translatable-block");
            if (!block) return;
            const original = block.querySelector(".original-text");
            const translated = block.querySelector(".translated-text");
            if (!original || !translated) return;

            translated.textContent = localTranslateToArabic(original.textContent);
            translated.classList.add("show");
        });
    });
}

setupTranslateButtons();

const translations = {
  en: {
    brand:'Rafeeq Ershad',dashboard:'Dashboard',schedule:'Schedule',solutions:'Solutions',activities:'Activities',reports:'Reports',archives:'Archives',logout:'Logout',admin:'Admin',studentRequest:'Student Request',appointments:'Appointments',teacherReferral:'Teacher Referral',staffLogin:'Staff Login',footer:'Rafeeq Ershad protects privacy while helping the school counselor manage cases, appointments, referrals, activities, reports, and archives.',
    homeEyebrow:'Smart school counseling system',homeTitle:'A safe bridge between students and the counselor.',homeText:'Rafeeq Ershad helps students request support, chat using a case ID, book appointments, and give feedback. It also helps the counselor organize cases, protect privacy, manage schedules, receive teacher referrals, and export reliable PDF reports.',submitCounseling:'Submit Counseling Request',enterChat:'Enter Case Chat',bookAppointment:'Book Appointment',teacherReferralLower:'Teacher referral',sessionFeedback:'Session feedback',staffLoginLower:'Staff login',privacyFirst:'Privacy first',privacyFirstText:'Private cases stay with the counselor and are hidden from administration reports.',workflowTitle:'Full guidance workflow',workflowText:'Cases, chats, schedule, appointments, referrals, feedback, activities, solutions, reports, and archives.',realUse:'Real school use',realUseText:'Students request suitable times while the counselor controls availability.',
    studentSide:'Student side',studentRequestTitle:'Submit a counseling request',studentRequestText:'You may keep your name empty. Save your Case ID after submitting.',studentName:'Student name',optional:'(optional)',requestTitle:'Request title',explainNeed:'Explain what you need',caseIdNote:'Your request receives a private Case ID for chat and follow-up.',createCase:'Create Case',caseIdIs:'Your Case ID is',saveId:'Save this ID. You will use it for chat and feedback.',openChat:'Open Chat',caseChat:'Case chat',enterCaseId:'Enter Case ID',caseId:'Case ID',back:'Back',writeMessage:'Write your message...',send:'Send',chooseTime:'Choose a counseling time',slotColors:'Green = free, yellow = maybe, red = busy.',requestAppointment:'Request appointment',clickSlot:'Click a green/yellow slot first.',reason:'Reason',requestAppointmentBtn:'Request Appointment',studentFeedback:'Student feedback',didHelp:'Did the session help?',rating:'Rating',benefit:'Did you benefit?',choose:'Choose',comment:'Comment',sendFeedback:'Send Feedback',teacherSide:'Teacher side',teacherReferralTitle:'Submit a teacher referral',teacherReferralText:'No teacher login. The teacher only enters their ID.',teacherId:'Teacher ID',ifKnown:'(if known)',referralTitle:'Referral title',problemType:'Problem type',urgency:'Urgency',description:'Description',keepPrivate:'Keep private from administration',sendReferral:'Send Referral',staffAccess:'Staff access',login:'Login',loginText:'Counselor sees private records. Administration only sees non-private summaries.',role:'Role',username:'Username',password:'Password',
    counselorDashboard:'Counselor dashboard',commandCenter:'Counseling Command Center',commandText:'Manage cases, privacy, chats, referrals, appointments, reports, archives, and feedback.',pdfReports:'PDF Reports',totalCases:'Total Cases',teacherReferrals:'Teacher Referrals',privateCases:'Private Cases',casesByType:'Cases by Type',casesByStatus:'Cases by Status',studentCases:'Student Cases',chat:'Chat',private:'Private',save:'Save',noCases:'No cases yet.',noReferrals:'No referrals yet.',noAppointments:'No appointments yet.',recentFeedback:'Recent Feedback',noFeedback:'No feedback yet.',adminSafeView:'Administration safe view',nonPrivateSummary:'Non-private guidance summary',adminText:'Administration only sees safe, non-private information.',visibleCases:'Visible Cases',privateCasesHidden:'Private Cases Hidden',visibleRefs:'Visible Referrals',visibleCasesByType:'Visible Cases by Type',visibleCasesByStatus:'Visible Cases by Status',visibleStudentCases:'Visible Student Cases',noNonPrivateCases:'No non-private cases.',visibleTeacherReferrals:'Visible Teacher Referrals',noNonPrivateReferrals:'No non-private referrals.',guidanceActivities:'Guidance Activities',noActivities:'No activities yet.',
    exportReliableReports:'Export reliable PDF reports',reportText:'Choose the time range. PDFs include charts, totals, and detailed report tables.',today:'Today',todayText:"Export today's records.",lastWeek:'Last week',lastWeekText:'Export the last 7 days.',last2Weeks:'Last 2 weeks',last2WeeksText:'Export the last 14 days.',lastMonth:'Last month',lastMonthText:'Export the last 30 days.',allRecords:'All records',allRecordsText:'Export everything available for your role.',schoolArchives:'School year archives',archiveText:'Export end-of-year archive PDFs.',schoolYearArchives:'School year archives',schoolYearText:'Export a complete reliable PDF for the selected school year.',currentYear:'Current school year',exportArchive:'Export archive',counselorSchedule:'Counselor schedule',editAvailability:'Edit availability',scheduleText:'Students can request green or yellow slots only.',saveSchedule:'Save Schedule',counselorResources:'Counselor resources',solutionsLibrary:'Solutions Library',solutionsText:'Add steps, research notes, and strategies for different problem types.',title:'Title',stepsGuidance:'Steps / guidance',sourceNote:'Research/source note',addSolution:'Add Solution',savedSolutions:'Saved Solutions',noSolutions:'No solutions yet.',activitiesText:'Add awareness programs and guidance sessions.',date:'Date',targetGroup:'Target group',topic:'Topic',status:'Status',addActivity:'Add Activity',activitiesBoard:'Activities Board'
  },
  ar: {
    brand:'رفيق إرشاد',dashboard:'لوحة التحكم',schedule:'الجدول',solutions:'الحلول',activities:'الأنشطة',reports:'التقارير',archives:'الأرشيف',logout:'تسجيل الخروج',admin:'الإدارة',studentRequest:'طلب طالب',appointments:'المواعيد',teacherReferral:'بلاغ معلم',staffLogin:'دخول الموظفين',footer:'رفيق إرشاد يحمي الخصوصية ويساعد المرشد على إدارة الحالات والمواعيد والإحالات والأنشطة والتقارير والأرشيف.',
    homeEyebrow:'نظام إرشاد مدرسي ذكي',homeTitle:'جسر آمن بين الطلاب والمرشد.',homeText:'يساعد رفيق إرشاد الطلاب على طلب الدعم والدخول إلى المحادثة باستخدام رقم الحالة وحجز المواعيد وتقديم التغذية الراجعة. كما يساعد المرشد على تنظيم الحالات وحماية الخصوصية وإدارة الجداول واستقبال إحالات المعلمين وتصدير تقارير PDF موثوقة.',submitCounseling:'إرسال طلب إرشادي',enterChat:'دخول محادثة الحالة',bookAppointment:'حجز موعد',teacherReferralLower:'إحالة معلم',sessionFeedback:'تغذية راجعة',staffLoginLower:'دخول الموظفين',privacyFirst:'الخصوصية أولا',privacyFirstText:'الحالات الخاصة تبقى عند المرشد ولا تظهر في تقارير الإدارة.',workflowTitle:'سير عمل إرشادي كامل',workflowText:'حالات، محادثات، جدول، مواعيد، إحالات، تغذية راجعة، أنشطة، حلول، تقارير، وأرشيف.',realUse:'استخدام مدرسي حقيقي',realUseText:'الطلاب يطلبون الأوقات المناسبة والمرشد يتحكم بالتوفر.',
    studentSide:'واجهة الطالب',studentRequestTitle:'إرسال طلب إرشادي',studentRequestText:'يمكنك ترك الاسم فارغا. احفظ رقم الحالة بعد الإرسال.',studentName:'اسم الطالب',optional:'(اختياري)',requestTitle:'عنوان الطلب',explainNeed:'اشرح ما تحتاجه',caseIdNote:'سيحصل طلبك على رقم حالة خاص للمحادثة والمتابعة.',createCase:'إنشاء حالة',caseIdIs:'رقم حالتك هو',saveId:'احفظ هذا الرقم لاستخدامه في المحادثة والتغذية الراجعة.',openChat:'فتح المحادثة',caseChat:'محادثة الحالة',enterCaseId:'أدخل رقم الحالة',caseId:'رقم الحالة',back:'رجوع',writeMessage:'اكتب رسالتك...',send:'إرسال',chooseTime:'اختر وقتا للإرشاد',slotColors:'الأخضر متاح، الأصفر غير مؤكد، الأحمر مشغول.',requestAppointment:'طلب موعد',clickSlot:'اضغط على خانة خضراء أو صفراء أولا.',reason:'السبب',requestAppointmentBtn:'طلب الموعد',studentFeedback:'تغذية راجعة من الطالب',didHelp:'هل ساعدتك الجلسة؟',rating:'التقييم',benefit:'هل استفدت؟',choose:'اختر',comment:'تعليق',sendFeedback:'إرسال التغذية الراجعة',teacherSide:'واجهة المعلم',teacherReferralTitle:'إرسال إحالة معلم',teacherReferralText:'لا يوجد تسجيل دخول للمعلم. المعلم يدخل رقمه فقط.',teacherId:'رقم المعلم',ifKnown:'(إذا كان معروفا)',referralTitle:'عنوان الإحالة',problemType:'نوع المشكلة',urgency:'الأولوية',description:'الوصف',keepPrivate:'إبقاؤها خاصة عن الإدارة',sendReferral:'إرسال الإحالة',staffAccess:'دخول الموظفين',login:'تسجيل الدخول',loginText:'المرشد يرى السجلات الخاصة. الإدارة ترى ملخصات غير خاصة فقط.',role:'الدور',username:'اسم المستخدم',password:'كلمة المرور',
    counselorDashboard:'لوحة المرشد',commandCenter:'مركز الإرشاد',commandText:'إدارة الحالات والخصوصية والمحادثات والإحالات والمواعيد والتقارير والأرشيف والتغذية الراجعة.',pdfReports:'تقارير PDF',totalCases:'إجمالي الحالات',teacherReferrals:'إحالات المعلمين',privateCases:'الحالات الخاصة',casesByType:'الحالات حسب النوع',casesByStatus:'الحالات حسب الحالة',studentCases:'حالات الطلاب',chat:'محادثة',private:'خاص',save:'حفظ',noCases:'لا توجد حالات بعد.',noReferrals:'لا توجد إحالات بعد.',noAppointments:'لا توجد مواعيد بعد.',recentFeedback:'آخر التغذية الراجعة',noFeedback:'لا توجد تغذية راجعة بعد.',adminSafeView:'عرض الإدارة الآمن',nonPrivateSummary:'ملخص إرشادي غير خاص',adminText:'الإدارة ترى المعلومات الآمنة وغير الخاصة فقط.',visibleCases:'الحالات الظاهرة',privateCasesHidden:'الحالات الخاصة المخفية',visibleRefs:'الإحالات الظاهرة',visibleCasesByType:'الحالات الظاهرة حسب النوع',visibleCasesByStatus:'الحالات الظاهرة حسب الحالة',visibleStudentCases:'حالات الطلاب الظاهرة',noNonPrivateCases:'لا توجد حالات غير خاصة.',visibleTeacherReferrals:'إحالات المعلمين الظاهرة',noNonPrivateReferrals:'لا توجد إحالات غير خاصة.',guidanceActivities:'الأنشطة الإرشادية',noActivities:'لا توجد أنشطة بعد.',
    exportReliableReports:'تصدير تقارير PDF موثوقة',reportText:'اختر الفترة الزمنية. تتضمن ملفات PDF رسوما بيانية وإجماليات وجداول تفصيلية.',today:'اليوم',todayText:'تصدير سجلات اليوم.',lastWeek:'آخر أسبوع',lastWeekText:'تصدير آخر 7 أيام.',last2Weeks:'آخر أسبوعين',last2WeeksText:'تصدير آخر 14 يوما.',lastMonth:'آخر شهر',lastMonthText:'تصدير آخر 30 يوما.',allRecords:'كل السجلات',allRecordsText:'تصدير كل ما هو متاح لدورك.',schoolArchives:'أرشيف السنوات الدراسية',archiveText:'تصدير ملفات أرشيف نهاية السنة.',schoolYearArchives:'أرشيف السنوات الدراسية',schoolYearText:'تصدير PDF كامل وموثوق للسنة الدراسية المحددة.',currentYear:'السنة الدراسية الحالية',exportArchive:'تصدير الأرشيف',counselorSchedule:'جدول المرشد',editAvailability:'تعديل التوفر',scheduleText:'يمكن للطلاب طلب الخانات الخضراء أو الصفراء فقط.',saveSchedule:'حفظ الجدول',counselorResources:'مصادر المرشد',solutionsLibrary:'مكتبة الحلول',solutionsText:'إضافة خطوات وملاحظات بحثية واستراتيجيات لأنواع المشكلات.',title:'العنوان',stepsGuidance:'خطوات / إرشادات',sourceNote:'ملاحظة بحثية أو مصدر',addSolution:'إضافة حل',savedSolutions:'الحلول المحفوظة',noSolutions:'لا توجد حلول بعد.',activitiesText:'إضافة برامج توعوية وجلسات إرشادية.',date:'التاريخ',targetGroup:'الفئة المستهدفة',topic:'الموضوع',status:'الحالة',addActivity:'إضافة نشاط',activitiesBoard:'لوحة الأنشطة'
  },
  es: {}, it: {}
};
translations.es = {...translations.en, brand:'Rafeeq Orientación', homeEyebrow:'Sistema inteligente de orientación escolar', homeTitle:'Un puente seguro entre estudiantes y el consejero.', submitCounseling:'Enviar solicitud de orientación', enterChat:'Entrar al chat del caso', bookAppointment:'Reservar cita', staffLogin:'Acceso del personal', reports:'Informes', archives:'Archivos', pdfReports:'Informes PDF', exportReliableReports:'Exportar informes PDF confiables', today:'Hoy', lastWeek:'Última semana', last2Weeks:'Últimas 2 semanas', lastMonth:'Último mes', allRecords:'Todos los registros'};
translations.it = {...translations.en, brand:'Rafeeq Orientamento', homeEyebrow:'Sistema intelligente di orientamento scolastico', homeTitle:'Un ponte sicuro tra studenti e consulente.', submitCounseling:'Invia richiesta di supporto', enterChat:'Entra nella chat del caso', bookAppointment:'Prenota appuntamento', staffLogin:'Accesso personale', reports:'Report', archives:'Archivi', pdfReports:'Report PDF', exportReliableReports:'Esporta report PDF affidabili', today:'Oggi', lastWeek:'Ultima settimana', last2Weeks:'Ultime 2 settimane', lastMonth:'Ultimo mese', allRecords:'Tutti i record'};

function applyLanguage(lang){
  const dict = translations[lang] || translations.en;
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
  document.querySelectorAll('[data-i18n]').forEach(el => { const k=el.dataset.i18n; if(dict[k]) el.textContent=dict[k]; });
  document.querySelectorAll('[data-i18n-placeholder]').forEach(el => { const k=el.dataset.i18nPlaceholder; if(dict[k]) el.placeholder=dict[k]; });
  localStorage.setItem('rafeeq_lang', lang);
}
const langSelect=document.getElementById('langSelect');
if(langSelect){ const saved=localStorage.getItem('rafeeq_lang')||'en'; langSelect.value=saved; applyLanguage(saved); langSelect.addEventListener('change',e=>applyLanguage(e.target.value)); }

async function loadCharts(){
 const typeChart=document.getElementById('typeChart'), statusChart=document.getElementById('statusChart'); if(!typeChart||!statusChart)return;
 const res=await fetch('/analytics'); if(!res.ok)return; const data=await res.json();
 const colors=['rgba(245,193,92,.9)','rgba(255,229,156,.9)','rgba(126,92,45,.9)','rgba(255,211,119,.9)','rgba(250,245,228,.9)','rgba(208,145,48,.9)'];
 const options={responsive:true,maintainAspectRatio:false,plugins:{legend:{position:'bottom',labels:{color:'#4b3a20',font:{family:'Inter'}}}}};
 new Chart(typeChart,{type:'pie',data:{labels:data.types.labels,datasets:[{data:data.types.values,backgroundColor:colors,borderColor:'#fffaf0',borderWidth:2}]},options});
 new Chart(statusChart,{type:'pie',data:{labels:data.statuses.labels,datasets:[{data:data.statuses.values,backgroundColor:colors,borderColor:'#fffaf0',borderWidth:2}]},options});
}
function setupSlotPicking(){const slotInput=document.getElementById('slotIdInput'); const radios=document.querySelectorAll('input[data-slot-id]'); if(!slotInput)return; radios.forEach(r=>r.addEventListener('change',()=>slotInput.value=r.dataset.slotId));}
loadCharts(); setupSlotPicking();
