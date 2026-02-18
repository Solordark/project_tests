import unittest

# Importujemy wszystkie klasy z osobnych plików
from test_register_user import TestRegisterUser
from test_auth_errors import TestAuthErrors
from test_mood_features import TestMoodFeatures
from test_quote_features import TestQuoteFeatures
from test_advice_features import TestAdviceFeatures
from test_mood_security import TestMoodSecurity
from test_additional_features import TestAdditionalFeatures

if __name__ == '__main__':
    unittest.main()