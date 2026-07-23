import enum


class EmploymentType(str, enum.Enum):
    WERKSTUDENT = "werkstudent_employment"
    REMOTE_PART_TIME = "remote_part_time_employment"
    INTERNSHIP = "internship"
    FREELANCE = "freelance_contract"
    TEMPORARY_PROJECT = "temporary_project"
    FULL_TIME = "full_time_employment"
    SHIFT_BASED = "shift_based_student_work"
    UNCLASSIFIED = "unclassified"


class SourceTier(str, enum.Enum):
    TIER_1_PRIMARY_DE_TECH = "tier_1_primary_de_tech"
    TIER_2_STUDENT_GRADUATE = "tier_2_student_graduate"
    TIER_3_RESEARCH_STARTUP = "tier_3_research_startup"
    TIER_4_REMOTE = "tier_4_remote"
    TIER_5_FREELANCE = "tier_5_freelance"
    SHIFT_WORK = "shift_work"
    MANUAL = "manual"


class JobStatus(str, enum.Enum):
    OPEN = "open"
    CLOSED = "closed"
    UNKNOWN = "unknown"


class EligibilityDecision(str, enum.Enum):
    ELIGIBLE = "eligible"
    REJECTED = "rejected"
    MANUAL_REVIEW = "manual_review"


class ApplicationStage(str, enum.Enum):
    DISCOVERED = "discovered"
    VERIFIED = "verified"
    ANALYSED = "analysed"
    DOCUMENTS_READY = "documents_ready"
    APPROVAL_REQUIRED = "approval_required"
    FORM_PREPARED = "form_prepared"
    SUBMITTED = "submitted"
    ASSESSMENT = "assessment"
    INTERVIEW = "interview"
    REJECTED = "rejected"
    OFFER = "offer"
    WITHDRAWN = "withdrawn"


class DocumentType(str, enum.Enum):
    RESUME = "resume"
    COVER_LETTER = "cover_letter"


class ResumeVariant(str, enum.Enum):
    FULL_STACK_AI = "full_stack_ai_engineering"
    CLOUD_DEVOPS = "cloud_devops_engineering"
    MLOPS_AI_INFRA = "mlops_ai_infrastructure"
    DATA_ENGINEERING = "data_engineering"
    IOT_EDGE_AI = "iot_edge_ai"
    AUTOMOTIVE_SOFTWARE = "automotive_software_engineering"


class ApprovalStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class AnswerReusePolicy(str, enum.Enum):
    APPROVED_FOR_REUSE = "approved_for_reuse"
    THIS_APPLICATION_ONLY = "this_application_only"
    ALWAYS_ASK = "always_ask"
    NEVER_AUTOMATIC = "never_automatic"
