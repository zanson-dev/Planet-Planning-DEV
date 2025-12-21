-- Add inline binary storage for diary images
ALTER TABLE project_diary_image
    ADD COLUMN image_data BLOB;

ALTER TABLE project_diary_image
    ADD COLUMN content_type TEXT;
